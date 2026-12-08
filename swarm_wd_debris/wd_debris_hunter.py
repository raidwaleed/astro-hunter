#!/usr/bin/env python3
"""
White Dwarf Planetary Debris & IR-Excess Hunter (Swarm Worker: brown-dwarfs)
Scans ALL-SKY ESA Gaia DR3 x AllWISE for nearby isolated white dwarfs (<200 pc, |b|>15 deg)
with strong W1/W2 infrared excess (dusty planetary debris disk or substellar companion):
  1. Single fast ESA Gaia DR3 TAP join: gaiadr3.gaia_source x allwise_best_neighbour x allwise_original_valid
     - parallax > 5.0 (<200 pc), parallax_over_error > 10, |b| > 15, RUWE < 1.4
     - WD locus: M_G > 10.0 + 2.6*(BP-RP), BP-RP in [-0.5, 0.6], G < 18.0
     - AllWISE IR excess: W2 < 15.8, G - W2 > 2.2, W1 - W2 > 0.35, ph_qual LIKE 'AA%', ext_flag = 0
  2. Harvard SIMBAD TAP (10" cone): records main_id & otype, flags plain WD* / NOT IN SIMBAD
     vs known CVs/binaries/AGNs.
  3. ESA Gaia DR3 neighbor check within 8": rejects any WD with another Gaia star within 6".
  4. Downloads Legacy Survey DR10 (pixscale=0.262", size=96) + unWISE NEO7 (pixscale=2.75", size=48)
     cutouts with 6" WISE-beam circle overlay, WiseView URLs, and saves wd_debris_candidates.csv +
     wd_debris_cutouts.png in /Users/a2251/.gemini/antigravity/scratch/astro-hunter/swarm_wd_debris/.
"""

import os
import time
import math
from io import BytesIO, StringIO
from concurrent.futures import ThreadPoolExecutor, as_completed

import numpy as np
import pandas as pd
import requests
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from PIL import Image

OUT_DIR = "/Users/a2251/.gemini/antigravity/scratch/astro-hunter/swarm_wd_debris"
CUTOUT_DIR = os.path.join(OUT_DIR, "cutouts")
os.makedirs(CUTOUT_DIR, exist_ok=True)

ESA_GAIA_TAP = "https://gea.esac.esa.int/tap-server/tap/sync"
HARVARD_SIMBAD_TAP = "https://simbad.harvard.edu/simbad/sim-tap/sync"

PLAIN_OR_NOVEL_OTYPES = {"", "WD*", "WD?", "PM*", "*", "Blue", "UV", "IR", "blu", "HV*"}
KNOWN_CONTAM_OTYPES = {
    "CV*", "CV?", "DN*", "NL*", "AM*", "No*", "No?", "EB*", "EA*", "EW*",
    "SB*", "**", "Sy*", "Sy1", "Sy2", "QSO", "AGN", "BLL", "Bla", "Y*O", "Y*?", "TT*", "PN", "PN?",
}


def gaia_tap_query(adql, timeout=60, retries=3):
    for attempt in range(retries):
        try:
            r = requests.post(
                ESA_GAIA_TAP,
                data={"REQUEST": "doQuery", "LANG": "ADQL", "FORMAT": "csv", "QUERY": adql},
                timeout=timeout,
            )
            if r.status_code == 200 and r.text.strip():
                txt = r.text.strip()
                if txt.startswith("<?xml") or "ERROR" in txt[:250]:
                    print(f"    [Gaia TAP WARN] {txt[:220]}", flush=True)
                    return None
                return pd.read_csv(StringIO(txt))
            else:
                print(f"    [Gaia TAP HTTP {r.status_code}] {r.text[:600].strip()}", flush=True)
                if r.status_code < 500:
                    return None
        except Exception as e:
            print(f"    [Gaia TAP EXC attempt {attempt+1}] {e}", flush=True)
        if attempt < retries - 1:
            time.sleep(2.5)
    return None


def query_gaia_allwise_wds():
    """Run all-sky Gaia DR3 x AllWISE query for nearby white dwarfs with strong W1/W2 excess."""
    adql_full = """
    SELECT TOP 200
        g.source_id, g.ra, g.dec, g.b,
        g.parallax, g.parallax_over_error,
        g.phot_g_mean_mag, g.bp_rp, g.ruwe,
        g.pmra, g.pmdec,
        x.angular_distance,
        a.designation, a.w1mpro, a.w2mpro, a.w3mpro,
        a.ph_qual, a.cc_flags, a.ext_flag
    FROM gaiadr3.gaia_source AS g
    JOIN gaiadr3.allwise_best_neighbour AS x ON g.source_id = x.source_id
    JOIN gaiadr1.allwise_original_valid AS a ON x.allwise_oid = a.allwise_oid
    WHERE g.parallax > 5.0
      AND g.parallax_over_error > 10.0
      AND (g.b > 15.0 OR g.b < -15.0)
      AND g.phot_g_mean_mag < 18.0
      AND g.bp_rp BETWEEN -0.5 AND 0.6
      AND (g.phot_g_mean_mag + 5.0 * LOG10(g.parallax / 100.0)) > (10.0 + 2.6 * g.bp_rp)
      AND g.ruwe < 1.4
      AND x.angular_distance < 2.5
      AND a.w1mpro IS NOT NULL
      AND a.w2mpro IS NOT NULL
      AND a.w2mpro < 15.8
      AND (g.phot_g_mean_mag - a.w2mpro) > 2.2
      AND (a.w1mpro - a.w2mpro) > 0.35
      AND a.ph_qual LIKE 'AA%'
      AND a.cc_flags LIKE '00%'
      AND a.ext_flag = 0
    """
    df = gaia_tap_query(adql_full, timeout=75, retries=3)
    if df is not None:
        return df

    print("    Retrying with minimal fallback schema (original_ext_source_id join, no cc_flags/ext_flag)...", flush=True)
    adql_fallback = """
    SELECT TOP 200
        g.source_id, g.ra, g.dec, g.b,
        g.parallax, g.parallax_over_error,
        g.phot_g_mean_mag, g.bp_rp, g.ruwe,
        g.pmra, g.pmdec,
        x.angular_distance,
        a.designation, a.w1mpro, a.w2mpro,
        a.ph_qual
    FROM gaiadr3.gaia_source AS g
    JOIN gaiadr3.allwise_best_neighbour AS x ON g.source_id = x.source_id
    JOIN gaiadr1.allwise_original_valid AS a ON x.original_ext_source_id = a.designation
    WHERE g.parallax > 5.0
      AND g.parallax_over_error > 10.0
      AND (g.b > 15.0 OR g.b < -15.0)
      AND g.phot_g_mean_mag < 18.0
      AND g.bp_rp BETWEEN -0.5 AND 0.6
      AND (g.phot_g_mean_mag + 5.0 * LOG10(g.parallax / 100.0)) > (10.0 + 2.6 * g.bp_rp)
      AND g.ruwe < 1.4
      AND x.angular_distance < 2.5
      AND a.w1mpro IS NOT NULL
      AND a.w2mpro IS NOT NULL
      AND a.w2mpro < 15.8
      AND (g.phot_g_mean_mag - a.w2mpro) > 2.2
      AND (a.w1mpro - a.w2mpro) > 0.35
      AND a.ph_qual LIKE 'AA%'
    """
    df = gaia_tap_query(adql_fallback, timeout=75, retries=3)
    return df if df is not None else pd.DataFrame()


def check_simbad(ra, dec, radius_as=10.0):
    rad_deg = radius_as / 3600.0
    adql = (
        f"SELECT main_id, otype, ra, dec FROM basic "
        f"WHERE 1=CONTAINS(POINT('ICRS', ra, dec), CIRCLE('ICRS', {ra:.6f}, {dec:.6f}, {rad_deg:.6f}))"
    )
    for attempt in range(2):
        try:
            r = requests.post(
                HARVARD_SIMBAD_TAP,
                data={"REQUEST": "doQuery", "LANG": "ADQL", "FORMAT": "json", "QUERY": adql},
                timeout=12,
            )
            if r.status_code == 200:
                rows = r.json().get("data", [])
                if not rows:
                    return "", "", np.nan
                cosd = math.cos(math.radians(dec))
                best = None
                for mid, otype, sra, sdec in rows:
                    sep = math.hypot((ra - float(sra)) * cosd * 3600.0, (dec - float(sdec)) * 3600.0)
                    if best is None or sep < best[0]:
                        best = (sep, str(mid).strip(), str(otype).strip())
                return best[1], best[2], round(best[0], 2)
        except Exception:
            if attempt == 0:
                time.sleep(0.5)
    return "ERR", "ERR", np.nan


def check_gaia_neighbors(source_id, ra, dec, radius_as=8.0):
    rad_deg = radius_as / 3600.0
    adql = (
        f"SELECT source_id, ra, dec, phot_g_mean_mag FROM gaiadr3.gaia_source "
        f"WHERE 1=CONTAINS(POINT('ICRS', ra, dec), CIRCLE('ICRS', {ra:.6f}, {dec:.6f}, {rad_deg:.6f}))"
    )
    nb = gaia_tap_query(adql, timeout=20, retries=2)
    if nb is None or len(nb) == 0:
        return -1, -1, np.nan, np.nan
    cosd = math.cos(math.radians(dec))
    sid_str = str(source_id).strip()
    n6, n8 = 0, 0
    min_sep, min_g = np.nan, np.nan
    for _, r in nb.iterrows():
        if str(r["source_id"]).strip() == sid_str:
            continue
        sep = math.hypot((ra - float(r["ra"])) * cosd * 3600.0, (dec - float(r["dec"])) * 3600.0)
        if sep <= 8.0:
            n8 += 1
            if sep <= 6.0:
                n6 += 1
            if math.isnan(min_sep) or sep < min_sep:
                min_sep = sep
                min_g = float(r["phot_g_mean_mag"]) if pd.notna(r["phot_g_mean_mag"]) else np.nan
    return n6, n8, (round(min_sep, 2) if not math.isnan(min_sep) else np.nan), (round(min_g, 2) if not math.isnan(min_g) else np.nan)


def vet_one(row):
    sid = str(row["source_id"]).strip()
    ra, dec = float(row["ra"]), float(row["dec"])

    sim_id, sim_otype, sim_sep = check_simbad(ra, dec, radius_as=10.0)
    n6, n8, nb_sep, nb_g = check_gaia_neighbors(sid, ra, dec, radius_as=8.0)

    if n6 > 0:
        cat = "GAIA_BLEND_6AS"
    elif sim_otype in KNOWN_CONTAM_OTYPES:
        cat = "KNOWN_CV_OR_BIN"
    elif sim_otype in PLAIN_OR_NOVEL_OTYPES:
        cat = "NOVEL_OR_PLAIN_WD"
    else:
        cat = "OTHER_SIMBAD"

    return {
        "simbad_id": sim_id if sim_id else "NOT IN SIMBAD",
        "simbad_otype": sim_otype if sim_otype else "NONE",
        "simbad_sep_as": sim_sep,
        "gaia_nb_6as": n6,
        "gaia_nb_8as": n8,
        "nearest_nb_sep_as": nb_sep,
        "nearest_nb_gmag": nb_g,
        "vet_category": cat,
    }


def wiseview_url(ra, dec):
    return (
        f"http://byw.tools/wiseview#ra={ra:.6f}&dec={dec:.6f}&size=120&band=3"
        f"&speed=125&minbright=-15.0&maxbright=120.0&window=1.0&diff_window=1"
        f"&linear=1&color=&zoom=2&border=0&gaia=1&invert=1&maxdyr=0"
    )


def fetch_cutout(ra, dec, layer, pixscale, size):
    url = (
        f"https://www.legacysurvey.org/viewer/jpeg-cutout"
        f"?ra={ra:.6f}&dec={dec:.6f}&layer={layer}&pixscale={pixscale}&size={size}"
    )
    try:
        r = requests.get(url, timeout=15)
        if r.status_code == 200 and r.headers.get("content-type", "").startswith("image"):
            im = Image.open(BytesIO(r.content)).convert("RGB")
            arr = np.asarray(im, dtype=float)
            valid = float(arr.mean()) > 2.5 and float(arr.std()) > 1.5
            return im, valid
    except Exception:
        pass
    return None, False


def render_cutout_pair(row, im_opt, im_ir, out_path):
    ra, dec = float(row["ra"]), float(row["dec"])
    fig, (ax0, ax1) = plt.subplots(1, 2, figsize=(8.2, 3.8))
    theta = np.linspace(0, 2 * np.pi, 100)

    # LS-DR10 Optical (pixscale=0.262, size=96 -> 6" radius = 22.9 px)
    if im_opt is not None:
        ax0.imshow(im_opt)
    else:
        ax0.text(0.5, 0.5, "Outside LS-DR10", ha="center", va="center", transform=ax0.transAxes)
    ax0.axhline(48, color="cyan", lw=0.6, alpha=0.7)
    ax0.axvline(48, color="cyan", lw=0.6, alpha=0.7)
    ax0.plot(48 + 22.9 * np.cos(theta), 48 + 22.9 * np.sin(theta), color="yellow", ls="--", lw=1.0, alpha=0.85)
    ax0.set_title("LS-DR10 Optical (25\"x25\", 6\" WISE beam)", fontsize=8.5)
    ax0.axis("off")

    # unWISE NEO7 (pixscale=2.75, size=48 -> 6" radius = 2.18 px)
    if im_ir is not None:
        ax1.imshow(im_ir)
    else:
        ax1.text(0.5, 0.5, "unWISE NA", ha="center", va="center", transform=ax1.transAxes)
    ax1.axhline(24, color="cyan", lw=0.6, alpha=0.7)
    ax1.axvline(24, color="cyan", lw=0.6, alpha=0.7)
    ax1.plot(24 + 2.18 * np.cos(theta), 24 + 2.18 * np.sin(theta), color="yellow", ls="--", lw=1.0, alpha=0.85)
    ax1.set_title("unWISE NEO7 (132\"x132\", 6\" beam)", fontsize=8.5)
    ax1.axis("off")

    fig.suptitle(
        f"Gaia DR3 {row['source_id']} | {row['simbad_id']} ({row['simbad_otype']})\n"
        f"d={row['dist_pc']:.1f}pc, G={row['phot_g_mean_mag']:.2f}, BP-RP={row['bp_rp']:.2f}, M_G={row['M_G']:.2f} | "
        f"W2={row['w2mpro']:.2f}, G-W2={row['G_W2']:.2f}, W1-W2={row['W1_W2']:.2f}",
        fontsize=8.5,
    )
    plt.tight_layout()
    plt.savefig(out_path, dpi=140)
    plt.close(fig)


def main():
    t0 = time.time()
    print("[1/4] Querying ESA Gaia DR3 x AllWISE for nearby white dwarfs (<200pc) with strong W1/W2 excess...", flush=True)
    df = query_gaia_allwise_wds()
    if len(df) == 0:
        print("No Gaia DR3 x AllWISE WD candidates returned.")
        return

    for col in ("ra", "dec", "b", "parallax", "parallax_over_error", "phot_g_mean_mag", "bp_rp", "ruwe", "pmra", "pmdec", "angular_distance", "w1mpro", "w2mpro", "w3mpro"):
        if col in df.columns:
            df[col] = pd.to_numeric(df[col], errors="coerce")

    df["dist_pc"] = np.round(1000.0 / df["parallax"], 1)
    df["M_G"] = np.round(df["phot_g_mean_mag"] + 5.0 * np.log10(df["parallax"] / 100.0), 2)
    df["G_W2"] = np.round(df["phot_g_mean_mag"] - df["w2mpro"], 2)
    df["W1_W2"] = np.round(df["w1mpro"] - df["w2mpro"], 2)
    df["W2_W3"] = np.round(df["w2mpro"] - df["w3mpro"], 2) if "w3mpro" in df.columns else np.nan

    print(f"[2/4] Retrieved {len(df)} raw Gaia-AllWISE IR-excess WDs in {time.time()-t0:.1f}s. Vetting against Harvard SIMBAD + Gaia DR3 8\" neighbors...", flush=True)

    vet_results = [None] * len(df)
    with ThreadPoolExecutor(max_workers=6) as ex:
        fut_map = {ex.submit(vet_one, row): idx for idx, row in df.iterrows()}
        for fut in as_completed(fut_map):
            idx = fut_map[fut]
            vet_results[idx] = fut.result()

    vdf = pd.concat([df.reset_index(drop=True), pd.DataFrame(vet_results)], axis=1)
    vdf["wiseview_url"] = [wiseview_url(float(r["ra"]), float(r["dec"])) for _, r in vdf.iterrows()]
    vdf["ls_viewer_url"] = [f"https://www.legacysurvey.org/viewer?ra={float(r['ra']):.6f}&dec={float(r['dec']):.6f}&layer=ls-dr10&zoom=15" for _, r in vdf.iterrows()]

    all_csv = os.path.join(OUT_DIR, "all_gaia_allwise_hits.csv")
    vdf.to_csv(all_csv, index=False)

    counts = vdf["vet_category"].value_counts().to_dict()
    print(f"[3/4] Vetting complete in {time.time()-t0:.1f}s! Breakdown: {counts}", flush=True)

    # Keep clean (0 Gaia neighbors within 6") candidates, prioritize NOVEL_OR_PLAIN_WD then OTHER_SIMBAD then KNOWN_CV_OR_BIN
    clean = vdf[vdf["gaia_nb_6as"] == 0].copy()
    cat_rank = {"NOVEL_OR_PLAIN_WD": 0, "OTHER_SIMBAD": 1, "KNOWN_CV_OR_BIN": 2}
    clean["cat_rank"] = clean["vet_category"].map(cat_rank).fillna(3)
    clean = clean.sort_values(["cat_rank", "W1_W2", "G_W2"], ascending=[True, False, False]).reset_index(drop=True)

    # Download LS-DR10 + unWISE NEO7 cutouts for top 12 clean candidates
    top_n = min(12, len(clean))
    print(f"[4/4] Fetching LS-DR10 + unWISE NEO7 cutouts for top {top_n} clean isolated WDs...", flush=True)
    plot_paths = [""] * len(clean)
    ls_valid_flags = [False] * len(clean)
    grid_items = []

    for i in range(top_n):
        r = clean.iloc[i]
        ra, dec = float(r["ra"]), float(r["dec"])
        im_opt, ok_opt = fetch_cutout(ra, dec, "ls-dr10", pixscale=0.262, size=96)
        im_ir, ok_ir = fetch_cutout(ra, dec, "unwise-neo7", pixscale=2.75, size=48)
        ls_valid_flags[i] = ok_opt
        cpath = os.path.join(CUTOUT_DIR, f"{i+1:02d}_Gaia_{r['source_id']}.png")
        render_cutout_pair(r, im_opt if ok_opt else None, im_ir, cpath)
        plot_paths[i] = cpath
        grid_items.append((r, im_opt if ok_opt else None, im_ir))
        print(
            f"    #{i+1:02d} [{r['vet_category']}] Gaia {r['source_id']} | {r['simbad_id']} ({r['simbad_otype']}) | "
            f"d={r['dist_pc']:.1f}pc, G={r['phot_g_mean_mag']:.2f}, M_G={r['M_G']:.2f}, BP-RP={r['bp_rp']:.2f} | "
            f"W2={r['w2mpro']:.2f}, G-W2={r['G_W2']:.2f}, W1-W2={r['W1_W2']:.2f} | LS-DR10={'OK' if ok_opt else 'OUT'}",
            flush=True,
        )

    clean["ls_dr10_ok"] = ls_valid_flags
    clean["plot_path"] = plot_paths
    clean_csv = os.path.join(OUT_DIR, "wd_debris_candidates.csv")
    clean.drop(columns=["cat_rank"]).to_csv(clean_csv, index=False)

    # Render combined grid PNG (top 10)
    grid_n = min(10, len(grid_items))
    if grid_n > 0:
        fig, axes = plt.subplots(grid_n, 2, figsize=(8.0, 2.7 * grid_n))
        if grid_n == 1:
            axes = np.array([axes])
        theta = np.linspace(0, 2 * np.pi, 100)
        for i in range(grid_n):
            r, im_opt, im_ir = grid_items[i]
            ax0, ax1 = axes[i, 0], axes[i, 1]
            if im_opt is not None:
                ax0.imshow(im_opt)
            else:
                ax0.text(0.5, 0.5, "Outside LS-DR10", ha="center", va="center", transform=ax0.transAxes)
            ax0.axhline(48, color="cyan", lw=0.6, alpha=0.7)
            ax0.axvline(48, color="cyan", lw=0.6, alpha=0.7)
            ax0.plot(48 + 22.9 * np.cos(theta), 48 + 22.9 * np.sin(theta), color="yellow", ls="--", lw=0.9, alpha=0.85)
            ax0.set_title(
                f"#{i+1} {r['simbad_id']} ({r['simbad_otype']}) | d={r['dist_pc']:.0f}pc\n"
                f"G={r['phot_g_mean_mag']:.2f}, BP-RP={r['bp_rp']:.2f}, M_G={r['M_G']:.2f}",
                fontsize=7.8,
            )
            ax0.axis("off")

            if im_ir is not None:
                ax1.imshow(im_ir)
            ax1.axhline(24, color="cyan", lw=0.6, alpha=0.7)
            ax1.axvline(24, color="cyan", lw=0.6, alpha=0.7)
            ax1.plot(24 + 2.18 * np.cos(theta), 24 + 2.18 * np.sin(theta), color="yellow", ls="--", lw=0.9, alpha=0.85)
            ax1.set_title(
                f"unWISE NEO7 | W2={r['w2mpro']:.2f}, G-W2={r['G_W2']:.2f}, W1-W2={r['W1_W2']:.2f}\n"
                f"RA={float(r['ra']):.5f}, Dec={float(r['dec']):.5f}",
                fontsize=7.8,
            )
            ax1.axis("off")

        plt.tight_layout()
        grid_path = os.path.join(OUT_DIR, "wd_debris_cutouts.png")
        plt.savefig(grid_path, dpi=140)
        plt.close(fig)
        print(f"    Saved {clean_csv} and {grid_path}", flush=True)


if __name__ == "__main__":
    main()
