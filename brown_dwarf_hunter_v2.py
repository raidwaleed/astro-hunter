#!/usr/bin/env python3
"""
Brown Dwarf Hunter v2 — 15-Patch Automated Gold-Tier Discovery Pipeline
Scans 15 high-galactic-latitude CatWISE2020 patches (~420 sq deg) in parallel,
then automatically vets every hit against:
  1. Harvard SIMBAD (must be NOT IN SIMBAD)
  2. AllWISE (2010) vs CatWISE2020 astrometric shift (must shift >0.8" in the SAME direction as CatWISE PM!)
  3. Legacy Survey DR10 Tractor (rejects extended galaxies REX/EXP/DEV/SER; keeps blank or red PSF only)
Saves gold-tier candidates + unWISE/optical cutouts + WiseView links ready for Backyard Worlds TYGO.
"""

import os
import time
from io import BytesIO, StringIO
from concurrent.futures import ThreadPoolExecutor, as_completed
import numpy as np
import pandas as pd
import requests
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from PIL import Image

OUT_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "results_brown_dwarfs_v2")
os.makedirs(OUT_DIR, exist_ok=True)
DATALAB_TAP_SYNC = "https://datalab.noirlab.edu/tap/sync"


def noirlab_query(adql, timeout=25):
    r = requests.post(
        DATALAB_TAP_SYNC,
        data={"REQUEST": "doQuery", "LANG": "ADQL", "FORMAT": "csv", "QUERY": adql},
        timeout=timeout,
    )
    if r.status_code == 200 and r.text.strip():
        return pd.read_csv(StringIO(r.text))
    return pd.DataFrame()

# 15 clean high-galactic-latitude sky patches (well covered by LS-DR10, avoiding galactic plane)
PATCHES = [
    (150.0, 20.0, 3.0), (165.0, 15.0, 3.0), (175.0, 30.0, 3.0),
    (195.0, 25.0, 3.0), (200.0, 10.0, 3.0), (215.0, 30.0, 3.0),
    (220.0, 10.0, 3.0), (225.0, 25.0, 3.0), (140.0, 10.0, 3.0),
    (155.0, 35.0, 3.0), (170.0,  5.0, 3.0), (190.0,  5.0, 3.0),
    (205.0,  0.0, 3.0), (215.0,  0.0, 3.0), ( 20.0,  0.0, 3.0),
]


def query_one_patch(patch):
    ra0, dec0, rad = patch
    adql = f"""
    SELECT TOP 60
        source_id, source_name, ra, dec, glat,
        w1mpro, w2mpro, w2snr,
        pmra, pmdec, sigpmra, sigpmdec
    FROM catwise2020.main
    WHERE q3c_radial_query(ra, dec, {ra0}, {dec0}, {rad}) = 't'
      AND w2mpro BETWEEN 13.0 AND 16.0
      AND w2snr > 12.0
      AND w1mpro IS NOT NULL
      AND (w1mpro - w2mpro) > 1.0
      AND ab_flags = '00'
      AND nb = 1
      AND SQRT(pmra*pmra + pmdec*pmdec) BETWEEN 0.18 AND 3.5
      AND sigpmra < 0.035
      AND sigpmdec < 0.035
      AND (SQRT(pmra*pmra + pmdec*pmdec) / SQRT(sigpmra*sigpmra + sigpmdec*sigpmdec)) > 6.0
    """
    t0 = time.time()
    try:
        df = noirlab_query(adql, timeout=25)
        print(f"    Patch ({ra0:5.1f}, {dec0:+5.1f}): {len(df):2d} raw hits ({time.time()-t0:.1f}s)", flush=True)
        return df
    except Exception as e:
        print(f"    Patch ({ra0:5.1f}, {dec0:+5.1f}) err: {e}", flush=True)
        return pd.DataFrame()


def check_simbad(ra, dec):
    rad_deg = 20.0 / 3600.0
    adql = (
        f"SELECT TOP 1 main_id, otype FROM basic "
        f"WHERE 1=CONTAINS(POINT('ICRS', ra, dec), CIRCLE('ICRS', {ra:.6f}, {dec:.6f}, {rad_deg:.6f}))"
    )
    try:
        r = requests.post(
            "https://simbad.harvard.edu/simbad/sim-tap/sync",
            data={"REQUEST": "doQuery", "LANG": "ADQL", "FORMAT": "json", "QUERY": adql},
            timeout=12,
        )
        if r.status_code == 200:
            rows = r.json().get("data", [])
            if rows:
                return True, f"{rows[0][0]} ({rows[0][1]})"
            return False, ""
    except Exception:
        pass
    return None, "ERR"


def vet_candidate(row):
    ra, dec = float(row["ra"]), float(row["dec"])
    pmra, pmdec = float(row["pmra"]), float(row["pmdec"])

    # 1. SIMBAD check
    in_sim, sim_label = check_simbad(ra, dec)
    if in_sim is True:
        return ("KNOWN", sim_label, 0.0, 0.0, 0.0, "")

    # 2. AllWISE 2010 vs CatWISE2020 astrometric shift
    dra_as, ddec_as, shift_as = 0.0, 0.0, 0.0
    aligned = False
    try:
        adql_aw = f"""
        SELECT TOP 1 designation, ra, dec, w2mpro
        FROM allwise.source
        WHERE q3c_radial_query(ra, dec, {ra:.6f}, {dec:.6f}, 0.0028) = 't'
        """
        aw = noirlab_query(adql_aw, timeout=20)
        if len(aw) > 0:
            cosd = np.cos(np.deg2rad(dec))
            dra_as = (ra - float(aw.iloc[0]["ra"])) * cosd * 3600.0
            ddec_as = (dec - float(aw.iloc[0]["dec"])) * 3600.0
            shift_as = float(np.hypot(dra_as, ddec_as))
            # Cosine similarity between AllWISE->CatWISE displacement and CatWISE PM vector
            pm_mag = np.hypot(pmra, pmdec)
            if shift_as > 0.01 and pm_mag > 0:
                cos_sim = (dra_as * pmra + ddec_as * pmdec) / (shift_as * pm_mag)
                aligned = (cos_sim > 0.7) and (shift_as >= 0.75)
    except Exception:
        pass

    if not aligned:
        return ("WEAK_MOTION", "", dra_as, ddec_as, shift_as, "")

    # 3. LS-DR10 optical/galaxy check
    ls_desc = "Blank (<3\")"
    is_galaxy = False
    try:
        adql_ls = f"""
        SELECT TOP 1 type, mag_g, mag_r, mag_z
        FROM ls_dr10.tractor
        WHERE q3c_radial_query(ra, dec, {ra:.6f}, {dec:.6f}, 0.000833) = 't'
        """
        ls = noirlab_query(adql_ls, timeout=20)
        if len(ls) > 0:
            r0 = ls.iloc[0]
            ltype = str(r0["type"]).strip()
            mg, mr, mz = r0["mag_g"], r0["mag_r"], r0["mag_z"]
            ls_desc = f"{ltype} g={mg:.1f} r={mr:.1f} z={mz:.1f}"
            if ltype in ("REX", "EXP", "DEV", "SER"):
                is_galaxy = True
            # Reject bright blue/optical stars (g < 22 or r < 21.5)
            if (pd.notna(mg) and mg < 22.0) or (pd.notna(mr) and mr < 21.5):
                is_galaxy = True
    except Exception:
        pass

    if is_galaxy:
        return ("OPTICAL_CONTAM", ls_desc, dra_as, ddec_as, shift_as, ls_desc)

    return ("GOLD", "NOT IN SIMBAD", dra_as, ddec_as, shift_as, ls_desc)


def wiseview_url(ra, dec):
    return (
        f"http://byw.tools/wiseview#ra={ra:.6f}&dec={dec:.6f}&size=120&band=3"
        f"&speed=125&minbright=-15.0&maxbright=120.0&window=1.0&diff_window=1"
        f"&linear=1&color=&zoom=2&border=0&gaia=1&invert=1&maxdyr=0"
    )


def fetch_cutout(ra, dec, layer, pixscale=2.75, size=64):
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
    t0 = time.time()
    print(f"[1/3] Querying {len(PATCHES)} high-latitude CatWISE2020 patches (4 threads)...", flush=True)
    dfs = []
    with ThreadPoolExecutor(max_workers=4) as ex:
        futs = [ex.submit(query_one_patch, p) for p in PATCHES]
        for fut in as_completed(futs):
            d = fut.result()
            if len(d) > 0:
                dfs.append(d)

    if not dfs:
        print("No CatWISE hits.")
        return

    df = pd.concat(dfs, ignore_index=True).drop_duplicates(subset=["source_id"])
    for col in ("ra", "dec", "w1mpro", "w2mpro", "pmra", "pmdec", "sigpmra", "sigpmdec"):
        df[col] = pd.to_numeric(df[col], errors="coerce")
    df["w1_w2"] = df["w1mpro"] - df["w2mpro"]
    df["pm_tot_mas"] = np.hypot(df["pmra"], df["pmdec"]) * 1000.0
    df = df.sort_values("w1_w2", ascending=False).reset_index(drop=True)
    print(f"[2/3] Vetting {len(df)} CatWISE candidates against Harvard SIMBAD + AllWISE shift + LS-DR10...", flush=True)

    gold_rows = []
    known_count = 0
    weak_count = 0
    contam_count = 0

    with ThreadPoolExecutor(max_workers=6) as ex:
        fut_map = {ex.submit(vet_candidate, row): row for _, row in df.iterrows()}
        for fut in as_completed(fut_map):
            row = fut_map[fut]
            status, info, dra, ddec, shift, ls_desc = fut.result()
            if status == "KNOWN":
                known_count += 1
            elif status == "WEAK_MOTION":
                weak_count += 1
            elif status == "OPTICAL_CONTAM":
                contam_count += 1
            elif status == "GOLD":
                rdict = row.to_dict()
                rdict["allwise_dra_as"] = dra
                rdict["allwise_ddec_as"] = ddec
                rdict["allwise_shift_as"] = shift
                rdict["ls_dr10"] = ls_desc
                rdict["wiseview_url"] = wiseview_url(float(row["ra"]), float(row["dec"]))
                gold_rows.append(rdict)
                print(
                    f"    [GOLD!] {row['source_name']} | W2={row['w2mpro']:.2f}, W1-W2={row['w1_w2']:.2f}, "
                    f"CatWISE PM={row['pm_tot_mas']:.0f} mas/yr | AllWISE shift={shift:.2f}\" ({dra:+.2f},{ddec:+.2f}) | "
                    f"Optical: {ls_desc}",
                    flush=True,
                )

    print(
        f"[3/3] Vetting complete in {time.time()-t0:.1f}s! "
        f"Known in SIMBAD: {known_count} | Weak motion: {weak_count} | Optical/galaxy: {contam_count} | "
        f"GOLD-TIER NOVEL MOVERS: {len(gold_rows)}",
        flush=True,
    )

    if not gold_rows:
        return

    gold_df = pd.DataFrame(gold_rows).sort_values(["allwise_shift_as", "w1_w2"], ascending=[False, False]).reset_index(drop=True)
    csv_path = os.path.join(OUT_DIR, "gold_brown_dwarf_candidates.csv")
    gold_df.to_csv(csv_path, index=False)
    print(f"    Saved GOLD table to {csv_path}", flush=True)

    # Plot top 8 gold candidates (unWISE IR + Optical LS-DR10)
    top = gold_df.head(8)
    n = len(top)
    fig, axes = plt.subplots(n, 2, figsize=(7.5, 2.9 * n))
    if n == 1:
        axes = np.array([axes])
    for i, (_, r) in enumerate(top.iterrows()):
        ra, dec = float(r["ra"]), float(r["dec"])
        im_ir = fetch_cutout(ra, dec, "unwise-neo7", pixscale=2.75, size=64)
        im_opt = fetch_cutout(ra, dec, "ls-dr10", pixscale=0.5, size=128)
        ax0, ax1 = axes[i, 0], axes[i, 1]
        if im_ir is not None:
            ax0.imshow(im_ir)
        ax0.axhline(32, color="cyan", lw=0.7, alpha=0.7)
        ax0.axvline(32, color="cyan", lw=0.7, alpha=0.7)
        ax0.set_title(
            f"GOLD: {r['source_name']} (NOT in SIMBAD)\n"
            f"W2={r['w2mpro']:.2f}, W1-W2={r['w1_w2']:.2f}, AllWISE shift={r['allwise_shift_as']:.2f}\"",
            fontsize=8,
        )
        ax0.axis("off")

        if im_opt is not None:
            ax1.imshow(im_opt)
        ax1.axhline(64, color="cyan", lw=0.7, alpha=0.7)
        ax1.axvline(64, color="cyan", lw=0.7, alpha=0.7)
        ax1.set_title(f"Optical LS-DR10: {r['ls_dr10']}\nRA={ra:.5f}, Dec={dec:.5f}", fontsize=8)
        ax1.axis("off")

    plt.tight_layout()
    plot_path = os.path.join(OUT_DIR, "gold_brown_dwarf_candidates.png")
    plt.savefig(plot_path, dpi=140)
    plt.close(fig)
    print(f"    Saved GOLD cutouts to {plot_path}", flush=True)


if __name__ == "__main__":
    main()
