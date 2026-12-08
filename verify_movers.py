#!/usr/bin/env python3
"""
Fast Multi-Epoch Brown Dwarf Motion Verifier (AllWISE 2010 vs CatWISE2020 + Harvard SIMBAD + unWISE Difference Dipole)
1. Checks Harvard SIMBAD mirror to verify whether each candidate is already known.
2. Queries NOIRLab Data Lab `allwise.source` (epoch ~2010.4) vs CatWISE2020 (epoch ~2015.4)
   to measure actual 5-year astrometric displacement.
3. Downloads Legacy Survey `unwise-neo4` vs `unwise-neo7` cutouts and computes the difference
   image (neo7 - neo4) to visually spot genuine moving dipoles!
"""

import os
from io import BytesIO
import numpy as np
import pandas as pd
import requests
import pyvo
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from PIL import Image

OUT_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "results_brown_dwarfs")
os.makedirs(OUT_DIR, exist_ok=True)

DATALAB_TAP = "https://datalab.noirlab.edu/tap"

CANDIDATES = [
    # (name, ra, dec, catwise_pmra_mas, catwise_pmdec_mas, w2, w1_w2, note)
    ("J121557.87+270154.2", 183.991141, 27.031725, -474.4,   92.2, 15.07, 2.55, "CONTROL (known BD)"),
    ("J135135.09+194445.6", 207.896211, 19.746024, -277.0,   46.0, 14.58, 1.83, "Blank optical #1"),
    ("J135128.91+183832.0", 207.870496, 18.642232,  147.0, -119.0, 15.11, 1.46, "Blank optical #2"),
    ("J134810.73+202824.9", 207.044747, 20.473608, -384.8, -110.3, 15.44, 1.46, "Blank optical #3"),
    ("J135543.33+213813.6", 208.930574, 21.637118,  811.7, -600.5, 15.93, 1.20, "Ultra-high PM test"),
]


def check_simbad_harvard(ra, dec, radius_arcsec=20.0):
    rad_deg = radius_arcsec / 3600.0
    adql = (
        f"SELECT TOP 1 main_id, otype FROM basic "
        f"WHERE 1=CONTAINS(POINT('ICRS', ra, dec), CIRCLE('ICRS', {ra:.6f}, {dec:.6f}, {rad_deg:.6f}))"
    )
    for url in (
        "https://simbad.harvard.edu/simbad/sim-tap/sync",
        "https://simbad.cds.unistra.fr/simbad/sim-tap/sync",
    ):
        try:
            r = requests.post(
                url,
                data={"REQUEST": "doQuery", "LANG": "ADQL", "FORMAT": "json", "QUERY": adql},
                timeout=12,
            )
            if r.status_code == 200:
                rows = r.json().get("data", [])
                if rows:
                    return f"{rows[0][0]} ({rows[0][1]})"
                return "NOT IN SIMBAD"
        except Exception:
            continue
    return "SIMBAD unavailable"


def query_allwise_and_lsdr10(service, ra, dec):
    """Check AllWISE (2010 epoch) displacement and LS-DR10 optical/z-band flux."""
    # AllWISE within 8 arcsec
    adql_aw = f"""
    SELECT TOP 1 designation, ra, dec, w1mpro, w2mpro, w2snr, w2mjdmean
    FROM allwise.source
    WHERE q3c_radial_query(ra, dec, {ra:.6f}, {dec:.6f}, 0.00222) = 't'
    """
    aw_info = "No AllWISE match (<8\")"
    dra_as, ddec_as, dt_yr = np.nan, np.nan, np.nan
    try:
        res = service.search(adql_aw).to_table().to_pandas()
        if len(res) > 0:
            row = res.iloc[0]
            cosd = np.cos(np.deg2rad(dec))
            # CatWISE2020 epoch is ~2015.4 (MJD ~57170)
            mjd_aw = float(row["w2mjdmean"]) if pd.notna(row["w2mjdmean"]) else 55350.0
            dt_yr = (57170.0 - mjd_aw) / 365.25
            dra_as = (ra - float(row["ra"])) * cosd * 3600.0
            ddec_as = (dec - float(row["dec"])) * 3600.0
            shift_as = np.hypot(dra_as, ddec_as)
            pm_est = (shift_as / dt_yr) * 1000.0 if dt_yr > 0.5 else 0.0
            aw_info = (
                f"AllWISE shift over {dt_yr:.1f}yr: ΔRA={dra_as:+.2f}\", ΔDec={ddec_as:+.2f}\" "
                f"(total {shift_as:.2f}\" => ~{pm_est:.0f} mas/yr)"
            )
    except Exception as e:
        aw_info = f"AllWISE err: {e}"

    # LS-DR10 tractor within 3 arcsec (check g, r, z mags!)
    adql_ls = f"""
    SELECT TOP 1 type, mag_g, mag_r, mag_i, mag_z
    FROM ls_dr10.tractor
    WHERE q3c_radial_query(ra, dec, {ra:.6f}, {dec:.6f}, 0.000833) = 't'
    """
    ls_info = "No LS-DR10 optical/z source (<3\")"
    try:
        res_ls = service.search(adql_ls).to_table().to_pandas()
        if len(res_ls) > 0:
            r0 = res_ls.iloc[0]
            ls_info = (
                f"LS-DR10 type={r0['type']} | "
                f"g={r0['mag_g']:.1f}, r={r0['mag_r']:.1f}, z={r0['mag_z']:.1f}"
            )
    except Exception as e:
        ls_info = f"LS-DR10 err: {e}"

    return aw_info, ls_info, dra_as, ddec_as


def fetch_cutout(ra, dec, layer, pixscale=2.75, size=48):
    url = (
        f"https://www.legacysurvey.org/viewer/jpeg-cutout"
        f"?ra={ra:.6f}&dec={dec:.6f}&layer={layer}&pixscale={pixscale}&size={size}"
    )
    try:
        r = requests.get(url, timeout=15)
        if r.status_code == 200 and r.headers.get("content-type", "").startswith("image"):
            return np.array(Image.open(BytesIO(r.content)), dtype=float)
    except Exception:
        pass
    return None


def main():
    service = pyvo.dal.TAPService(DATALAB_TAP)
    print("Checking AllWISE (2010) vs CatWISE2020 motion, LS-DR10 z-band, & Harvard SIMBAD...\n", flush=True)

    fig, axes = plt.subplots(len(CANDIDATES), 3, figsize=(10.5, 2.8 * len(CANDIDATES)))

    for i, (name, ra, dec, c_pmra, c_pmdec, w2, w1w2, note) in enumerate(CANDIDATES):
        sim = check_simbad_harvard(ra, dec)
        aw_info, ls_info, dra, ddec = query_allwise_and_lsdr10(service, ra, dec)
        print(
            f"[{i+1}] {name} ({note}) | W2={w2:.2f}, W1-W2={w1w2:.2f}, CatWISE PM=({c_pmra:+.0f}, {c_pmdec:+.0f}) mas/yr\n"
            f"    SIMBAD:   {sim}\n"
            f"    Motion:   {aw_info}\n"
            f"    Optical:  {ls_info}\n",
            flush=True,
        )

        # Fetch unWISE neo4 vs neo7 cutouts and compute difference dipole
        im4 = fetch_cutout(ra, dec, "unwise-neo4", pixscale=2.75, size=48)
        im7 = fetch_cutout(ra, dec, "unwise-neo7", pixscale=2.75, size=48)
        ax0, ax1, ax2 = axes[i, 0], axes[i, 1], axes[i, 2]
        if im4 is not None:
            ax0.imshow(im4 / 255.0)
        ax0.axhline(24, color="cyan", lw=0.6, alpha=0.6)
        ax0.axvline(24, color="cyan", lw=0.6, alpha=0.6)
        ax0.set_title(f"{name}\nunWISE NEO4 (earlier)", fontsize=8)
        ax0.axis("off")

        if im7 is not None:
            ax1.imshow(im7 / 255.0)
        ax1.axhline(24, color="cyan", lw=0.6, alpha=0.6)
        ax1.axvline(24, color="cyan", lw=0.6, alpha=0.6)
        ax1.set_title(f"unWISE NEO7 (later)\nSIMBAD: {sim[:28]}", fontsize=8)
        ax1.axis("off")

        if im4 is not None and im7 is not None:
            diff = np.mean(im7 - im4, axis=2)
            vmax = max(np.percentile(np.abs(diff), 99), 5.0)
            ax2.imshow(diff, cmap="bwr", vmin=-vmax, vmax=vmax)
        ax2.axhline(24, color="black", lw=0.6, alpha=0.5)
        ax2.axvline(24, color="black", lw=0.6, alpha=0.5)
        ax2.set_title(f"NEO7 - NEO4 Diff (red/blue = motion)\n{note}", fontsize=8)
        ax2.axis("off")

    plt.tight_layout()
    plot_path = os.path.join(OUT_DIR, "motion_dipole_verification.png")
    plt.savefig(plot_path, dpi=140)
    plt.close(fig)
    print(f"Saved dipole verification plot to {plot_path}", flush=True)


if __name__ == "__main__":
    main()
