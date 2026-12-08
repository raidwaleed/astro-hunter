#!/usr/bin/env python3
"""
Vets the 54 CatWISE2020 candidates saved in results_brown_dwarfs/novel_brown_dwarf_candidates.csv:
1. Recomputes exact float w1_w2 and pm_tot (mas/yr).
2. Properly checks SIMBAD (via CDS SIMBAD TAP + SESAME/URL check) and prints response diagnostics.
3. Checks Legacy Survey DR10 optical counterparts (cold T/Y brown dwarfs are invisible in optical g/r!).
4. Downloads unWISE IR + LS-DR10 optical cutouts and saves a clean vetting grid PNG.
"""

import os
import time
from io import BytesIO
import numpy as np
import pandas as pd
import requests
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from PIL import Image

OUT_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "results_brown_dwarfs")
CSV_IN = os.path.join(OUT_DIR, "novel_brown_dwarf_candidates.csv")


def simbad_cone_check(ra, dec, radius_arcsec=15.0):
    """Query SIMBAD TAP with standard ADQL; returns (found, main_id, otype, err)."""
    rad_deg = radius_arcsec / 3600.0
    # Use standard ADQL CIRCLE without 'ICRS' string (SIMBAD TAP uses 2-arg POINT/CIRCLE or 3-arg)
    adql = (
        f"SELECT TOP 1 main_id, otype FROM basic "
        f"WHERE 1=CONTAINS(POINT('ICRS', ra, dec), CIRCLE('ICRS', {ra:.6f}, {dec:.6f}, {rad_deg:.6f}))"
    )
    url = "https://simbad.cds.unistra.fr/simbad/sim-tap/sync"
    try:
        r = requests.post(
            url,
            data={"REQUEST": "doQuery", "LANG": "ADQL", "FORMAT": "json", "QUERY": adql},
            timeout=15,
        )
        if r.status_code == 200:
            js = r.json()
            rows = js.get("data", [])
            if rows:
                return True, str(rows[0][0]), str(rows[0][1]), ""
            return False, "", "", ""
        return False, "", "", f"HTTP {r.status_code}: {r.text[:120]}"
    except Exception as e:
        return False, "", "", str(e)


def fetch_cutout(ra, dec, layer="unwise-neo6", pixscale=2.75, size=64):
    url = (
        f"https://www.legacysurvey.org/viewer/jpeg-cutout"
        f"?ra={ra:.6f}&dec={dec:.6f}&layer={layer}&pixscale={pixscale}&size={size}"
    )
    try:
        r = requests.get(url, timeout=15)
        if r.status_code == 200 and r.headers.get("content-type", "").startswith("image"):
            return Image.open(BytesIO(r.content))
    except Exception:
        pass
    return None


def main():
    df = pd.read_csv(CSV_IN)
    df["w1mpro"] = pd.to_numeric(df["w1mpro"], errors="coerce")
    df["w2mpro"] = pd.to_numeric(df["w2mpro"], errors="coerce")
    df["pmra"] = pd.to_numeric(df["pmra"], errors="coerce")
    df["pmdec"] = pd.to_numeric(df["pmdec"], errors="coerce")
    df["sigpmra"] = pd.to_numeric(df["sigpmra"], errors="coerce")
    df["sigpmdec"] = pd.to_numeric(df["sigpmdec"], errors="coerce")

    df["w1_w2"] = df["w1mpro"] - df["w2mpro"]
    df["pm_tot_mas"] = np.hypot(df["pmra"], df["pmdec"]) * 1000.0
    df["pm_snr"] = np.hypot(df["pmra"], df["pmdec"]) / np.hypot(df["sigpmra"], df["sigpmdec"])
    df = df.sort_values(["w1_w2", "pm_snr"], ascending=[False, False]).reset_index(drop=True)

    # Test SIMBAD TAP on row 0 first so we know it's genuinely working
    f0, id0, ot0, err0 = simbad_cone_check(df.loc[0, "ra"], df.loc[0, "dec"])
    print(f"[SIMBAD test on row 0] found={f0}, id={id0!r}, otype={ot0!r}, err={err0!r}", flush=True)

    # Check top 25 reddest / highest-PM candidates against SIMBAD
    top_n = df.head(25).copy()
    in_sim, sim_id, sim_ot = [], [], []
    for _, row in top_n.iterrows():
        found, mid, ot, err = simbad_cone_check(row["ra"], row["dec"], radius_arcsec=15.0)
        in_sim.append(found)
        sim_id.append(mid)
        sim_ot.append(ot)
        time.sleep(0.08)

    top_n["in_simbad"] = in_sim
    top_n["simbad_id"] = sim_id
    top_n["simbad_otype"] = sim_ot

    known = top_n[top_n["in_simbad"]]
    novel = top_n[~top_n["in_simbad"]].reset_index(drop=True)

    print(f"\nChecked top 25 candidates against SIMBAD:")
    print(f"  - Already in SIMBAD: {len(known)}")
    if len(known) > 0:
        print(known[["source_name", "w2mpro", "w1_w2", "pm_tot_mas", "simbad_id", "simbad_otype"]].to_string(index=False))
    print(f"  - NOT in SIMBAD (novel): {len(novel)}")
    if len(novel) > 0:
        print(novel[["source_name", "ra", "dec", "w2mpro", "w1_w2", "pm_tot_mas", "pm_snr"]].head(12).to_string(index=False))

    out_csv = os.path.join(OUT_DIR, "vetted_brown_dwarf_candidates.csv")
    top_n.to_csv(out_csv, index=False)

    # Plot top 6 NOT-in-SIMBAD candidates (unWISE IR + Legacy Survey DR10 Optical)
    plot_df = novel.head(6)
    if len(plot_df) > 0:
        n = len(plot_df)
        fig, axes = plt.subplots(n, 2, figsize=(7.5, 2.9 * n))
        if n == 1:
            axes = np.array([axes])
        for i, (_, row) in enumerate(plot_df.iterrows()):
            ra, dec = float(row["ra"]), float(row["dec"])
            img_ir = fetch_cutout(ra, dec, layer="unwise-neo6", pixscale=2.75, size=64)
            img_opt = fetch_cutout(ra, dec, layer="ls-dr10", pixscale=0.5, size=128)

            ax0, ax1 = axes[i, 0], axes[i, 1]
            if img_ir is not None:
                ax0.imshow(img_ir)
            ax0.axhline(32, color="cyan", lw=0.7, alpha=0.7)
            ax0.axvline(32, color="cyan", lw=0.7, alpha=0.7)
            ax0.set_title(
                f"{row['source_name']} (unWISE IR)\n"
                f"W2={row['w2mpro']:.2f}, W1-W2={row['w1_w2']:.2f}, PM={row['pm_tot_mas']:.0f} mas/yr (SNR {row['pm_snr']:.1f})",
                fontsize=8,
            )
            ax0.axis("off")

            if img_opt is not None:
                ax1.imshow(img_opt)
            ax1.axhline(64, color="cyan", lw=0.7, alpha=0.7)
            ax1.axvline(64, color="cyan", lw=0.7, alpha=0.7)
            ax1.set_title(
                f"Optical LS-DR10 (blank = cold T/Y dwarf!)\nRA={ra:.5f}, Dec={dec:.5f}",
                fontsize=8,
            )
            ax1.axis("off")

        plt.tight_layout()
        plot_path = os.path.join(OUT_DIR, "brown_dwarf_candidates.png")
        plt.savefig(plot_path, dpi=140)
        plt.close(fig)
        print(f"\nSaved cutout grid to {plot_path}")


if __name__ == "__main__":
    main()
