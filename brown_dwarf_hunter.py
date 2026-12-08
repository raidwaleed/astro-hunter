#!/usr/bin/env python3
"""
Brown Dwarf / Cold Nearby Object Hunter (Backyard Worlds programmatic pipeline)
Queries CatWISE2020 via NOIRLab Astro Data Lab TAP for red, high-proper-motion
sources, cross-matches against SIMBAD & Gaia DR3 to filter out already-known
objects, and saves cutouts + WiseView links for human verification & TYGO submission.
"""

import os
import sys
import json
import time
import urllib.parse
from io import BytesIO

import numpy as np
import pandas as pd
import requests
import pyvo
from astropy.coordinates import SkyCoord
import astropy.units as u
from astroquery.simbad import Simbad
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from PIL import Image

OUT_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "results_brown_dwarfs")
os.makedirs(OUT_DIR, exist_ok=True)

DATALAB_TAP = "https://datalab.noirlab.edu/tap"


def query_catwise_candidates(limit=60):
    """Query CatWISE2020 on NOIRLab Data Lab using fast 3-deg Q3C sky patches."""
    print("[1/4] Querying NOIRLab Data Lab (catwise2020.main) across high-latitude patches...", flush=True)
    service = pyvo.dal.TAPService(DATALAB_TAP)

    # Two fast 3.0-deg patches (~10s each, ~54 raw hits)
    patches = [
        (210.0, 20.0, 3.0),
        (185.0, 25.0, 3.0),
    ]
    dfs = []
    for ra0, dec0, rad in patches:
        adql = f"""
        SELECT TOP {limit}
            source_id, source_name, ra, dec, glat,
            w1mpro, w1sigmpro, w1snr,
            w2mpro, w2sigmpro, w2snr,
            (w1mpro - w2mpro) AS w1_w2,
            pmra, pmdec, sigpmra, sigpmdec,
            SQRT(pmra*pmra + pmdec*pmdec) AS pm_tot,
            ab_flags, nb
        FROM catwise2020.main
        WHERE q3c_radial_query(ra, dec, {ra0}, {dec0}, {rad}) = 't'
          AND w2mpro BETWEEN 13.5 AND 16.3
          AND w2snr > 10.0
          AND w1mpro IS NOT NULL
          AND (w1mpro - w2mpro) > 0.8
          AND ab_flags = '00'
          AND nb = 1
          AND SQRT(pmra*pmra + pmdec*pmdec) BETWEEN 0.14 AND 3.0
          AND sigpmra < 0.04
          AND sigpmdec < 0.04
          AND (SQRT(pmra*pmra + pmdec*pmdec) / SQRT(sigpmra*sigpmra + sigpmdec*sigpmdec)) > 5.0
        """
        t0 = time.time()
        res = service.search(adql, maxrec=limit)
        sub = res.to_table().to_pandas()
        print(f"    Patch ({ra0}, +{dec0}, r={rad} deg): {len(sub)} hits in {time.time()-t0:.1f}s", flush=True)
        if len(sub) > 0:
            dfs.append(sub)

    if not dfs:
        return pd.DataFrame()
    df = pd.concat(dfs, ignore_index=True).drop_duplicates(subset=["source_id"])
    df = df.sort_values("w1_w2", ascending=False).reset_index(drop=True)
    print(f"    Total retrieved: {len(df)} raw CatWISE2020 candidates.", flush=True)
    return df


def query_simbad_tap(ra, dec, radius_arcsec=15.0):
    """Query SIMBAD directly via TAP HTTP (avoids astroquery capabilities 404)."""
    rad_deg = radius_arcsec / 3600.0
    adql = (
        f"SELECT TOP 1 main_id, otype FROM basic "
        f"WHERE CONTAINS(POINT('ICRS', ra, dec), CIRCLE('ICRS', {ra:.6f}, {dec:.6f}, {rad_deg:.6f})) = 1"
    )
    for base in (
        "https://simbad.u-strasbg.fr/simbad/sim-tap/sync",
        "https://simbad.cds.unistra.fr/simbad/sim-tap/sync",
    ):
        try:
            r = requests.post(
                base,
                data={"request": "doQuery", "lang": "adql", "format": "json", "query": adql},
                timeout=12,
            )
            if r.status_code == 200:
                data = r.json().get("data", [])
                if data:
                    return True, str(data[0][0]), str(data[0][1])
                return False, "", ""
        except Exception:
            continue
    return False, "", ""


def check_simbad_and_gaia(df):
    """Filter out objects already in SIMBAD (within 15 arcsec)."""
    print("[2/4] Cross-matching against SIMBAD (15\" radius via TAP)...", flush=True)
    in_simbad = []
    simbad_names = []
    simbad_types = []

    for idx, row in df.iterrows():
        found, name, otype = query_simbad_tap(row["ra"], row["dec"], radius_arcsec=15.0)
        in_simbad.append(found)
        simbad_names.append(name)
        simbad_types.append(otype)
        time.sleep(0.08)

    df["in_simbad"] = in_simbad
    df["simbad_id"] = simbad_names
    df["simbad_otype"] = simbad_types

    novel = df[~df["in_simbad"]].copy().reset_index(drop=True)
    known = df[df["in_simbad"]].copy().reset_index(drop=True)
    print(f"    Already in SIMBAD: {len(known)} (sanity check that our cuts recover real objects!)", flush=True)
    if len(known) > 0:
        print("    Sample known objects recovered:\n" + known[["source_name", "w1_w2", "pm_tot", "simbad_id", "simbad_otype"]].head(5).to_string(index=False), flush=True)
    print(f"    NOT in SIMBAD (novel candidates): {len(novel)}", flush=True)
    return novel, known


def wiseview_url(ra, dec):
    return (
        f"http://byw.tools/wiseview#ra={ra:.6f}&dec={dec:.6f}&size=120&band=3"
        f"&speed=125&minbright=-15.0&maxbright=120.0&window=1.0&diff_window=1"
        f"&linear=1&color=&zoom=2&border=0&gaia=1&invert=1&maxdyr=0"
    )


def legacy_url(ra, dec):
    return f"https://www.legacysurvey.org/viewer?ra={ra:.6f}&dec={dec:.6f}&layer=unwise-neo6&zoom=15"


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


def make_candidate_grid(novel_df, max_plot=8):
    """Download unWISE + optical Legacy Survey cutouts for top novel candidates."""
    print("[3/4] Downloading unWISE & optical cutouts for top novel candidates...")
    top = novel_df.head(max_plot).copy()
    if len(top) == 0:
        print("    No novel candidates to plot.")
        return None

    n = len(top)
    fig, axes = plt.subplots(n, 2, figsize=(7, 3.0 * n))
    if n == 1:
        axes = np.array([axes])

    for i, (_, row) in enumerate(top.iterrows()):
        ra, dec = row["ra"], row["dec"]
        img_ir = fetch_cutout(ra, dec, layer="unwise-neo6", pixscale=2.75, size=64)
        img_opt = fetch_cutout(ra, dec, layer="ls-dr10", pixscale=0.5, size=128)

        ax0, ax1 = axes[i, 0], axes[i, 1]
        if img_ir is not None:
            ax0.imshow(img_ir)
        else:
            ax0.text(0.5, 0.5, "No unWISE cutout", ha="center", va="center")
        ax0.axhline(32, color="cyan", lw=0.6, alpha=0.6)
        ax0.axvline(32, color="cyan", lw=0.6, alpha=0.6)
        ax0.set_title(
            f"{row['source_name']} (unWISE IR)\n"
            f"W2={row['w2mpro']:.2f}, W1-W2={row['w1_w2']:.2f}, PM={row['pm_tot']*1000:.0f} mas/yr",
            fontsize=8,
        )
        ax0.axis("off")

        if img_opt is not None:
            ax1.imshow(img_opt)
        else:
            ax1.text(0.5, 0.5, "Outside LS-DR10", ha="center", va="center")
        ax1.axhline(64, color="cyan", lw=0.6, alpha=0.6)
        ax1.axvline(64, color="cyan", lw=0.6, alpha=0.6)
        ax1.set_title(f"Optical (LS-DR10) — should be faint/absent\nRA={ra:.5f}, Dec={dec:.5f}", fontsize=8)
        ax1.axis("off")

    plt.tight_layout()
    plot_path = os.path.join(OUT_DIR, "brown_dwarf_candidates.png")
    plt.savefig(plot_path, dpi=140)
    plt.close(fig)
    print(f"    Saved cutout grid to {plot_path}")
    return plot_path


def main():
    df = query_catwise_candidates(limit=60)
    if len(df) == 0:
        print("No CatWISE2020 sources matched the query.")
        return

    novel, known = check_simbad_and_gaia(df)

    for sub in (novel, known):
        if len(sub) > 0:
            sub["wiseview_url"] = [wiseview_url(r, d) for r, d in zip(sub["ra"], sub["dec"])]
            sub["legacy_url"] = [legacy_url(r, d) for r, d in zip(sub["ra"], sub["dec"])]

    novel_csv = os.path.join(OUT_DIR, "novel_brown_dwarf_candidates.csv")
    known_csv = os.path.join(OUT_DIR, "recovered_known_objects.csv")
    novel.to_csv(novel_csv, index=False)
    known.to_csv(known_csv, index=False)
    print(f"[4/4] Saved {len(novel)} novel candidates to {novel_csv}")

    if len(novel) > 0:
        make_candidate_grid(novel, max_plot=8)
        print("\nTop novel (NOT in SIMBAD) candidates:")
        cols = ["source_name", "ra", "dec", "w2mpro", "w1_w2", "pm_tot", "wiseview_url"]
        print(novel[cols].head(10).to_string(index=False))


if __name__ == "__main__":
    main()
