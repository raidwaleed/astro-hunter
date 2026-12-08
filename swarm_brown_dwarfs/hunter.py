#!/usr/bin/env python3
"""
Brown Dwarf Hunter — Round 2B Deep South Extension (Swarm Worker: brown-dwarfs)
Sweeps 32 deep-southern high-galactic-latitude 3-deg cones (Dec -62 to -38, |glat| > 25 deg,
outside SDSS & Pan-STARRS footprint, inside DES/LS-DR10!) via IRSA TAP catwise_2020:
  - W2 = 15.5 to 17.0, w2snr > 10
  - W1 - W2 > 1.5 OR W1 dropout (w1mpro IS NULL)
  - PM > 250 mas/yr, PM SNR > 5.0, sigpm < 0.08
  - ab_flags = '00', cc_flags = '0000', nb = 1
Strict anti-blend + SIMBAD + AllWISE + LS-DR10 + unWISE NEO4/NEO7 cutouts.
"""

import os
import time
import math
from io import BytesIO, StringIO
from concurrent.futures import ThreadPoolExecutor, as_completed

import numpy as np
import pandas as pd
import requests
from astropy.coordinates import SkyCoord
import astropy.units as u
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from PIL import Image

OUT_DIR = "/Users/a2251/.gemini/antigravity/scratch/astro-hunter/swarm_brown_dwarfs/round2/deep_south"
CUTOUT_DIR = os.path.join(OUT_DIR, "cutouts")
os.makedirs(CUTOUT_DIR, exist_ok=True)

IRSA_TAP_SYNC = "https://irsa.ipac.caltech.edu/TAP/sync"
HARVARD_SIMBAD_TAP = "https://simbad.harvard.edu/simbad/sim-tap/sync"


def tap_query(url, adql, timeout=55, retries=2):
    for attempt in range(retries):
        try:
            r = requests.post(
                url,
                data={"REQUEST": "doQuery", "LANG": "ADQL", "FORMAT": "csv", "QUERY": adql},
                timeout=timeout,
            )
            if r.status_code == 200 and r.text.strip():
                txt = r.text.strip()
                if txt.startswith("<?xml") or "ERROR" in txt[:200]:
                    return pd.DataFrame()
                return pd.read_csv(StringIO(txt))
            elif r.status_code < 500:
                return pd.DataFrame()
        except Exception:
            if attempt < retries - 1:
                time.sleep(1.5)
    return pd.DataFrame()


def build_deep_south_patches():
    """32 clean deep-southern cones (Dec -60 to -40, |glat| > 25 deg, DES/LS-DR10 footprint)."""
    candidates = [
        # Dec -42
        (5.0, -42.0), (18.0, -42.0), (31.0, -42.0), (44.0, -42.0), (57.0, -42.0), (70.0, -42.0),
        (315.0, -42.0), (328.0, -42.0), (341.0, -42.0), (354.0, -42.0),
        # Dec -51
        (10.0, -51.0), (25.0, -51.0), (40.0, -51.0), (55.0, -51.0), (70.0, -51.0),
        (305.0, -51.0), (320.0, -51.0), (335.0, -51.0), (350.0, -51.0),
        # Dec -60
        (15.0, -60.0), (35.0, -60.0), (55.0, -60.0), (75.0, -60.0),
        (300.0, -60.0), (320.0, -60.0), (340.0, -60.0), (358.0, -60.0),
        # Extra SGC Dec -35 / -46
        (22.0, -46.0), (48.0, -46.0), (310.0, -46.0), (332.0, -46.0), (348.0, -46.0),
    ]
    patches = []
    for ra, dec in candidates:
        c = SkyCoord(ra=ra * u.deg, dec=dec * u.deg, frame="icrs")
        glat = c.galactic.b.deg
        if abs(glat) >= 25.0:
            patches.append((ra, dec, 3.0, glat))
    return patches


def query_one_patch(patch):
    ra0, dec0, rad, glat = patch
    t0 = time.time()
    adql = f"""
    SELECT TOP 80
        source_id, source_name, ra, dec, glat,
        w1mpro, w2mpro, w2snr,
        pmra, pmdec, sigpmra, sigpmdec
    FROM catwise_2020
    WHERE CONTAINS(POINT('ICRS', ra, dec), CIRCLE('ICRS', {ra0}, {dec0}, {rad})) = 1
      AND w2mpro BETWEEN 15.5 AND 17.0
      AND w2snr > 10.0
      AND (w1mpro IS NULL OR (w1mpro - w2mpro) > 1.5)
      AND ab_flags = '00'
      AND cc_flags = '0000'
      AND nb = 1
      AND sigpmra < 0.08 AND sigpmdec < 0.08
      AND SQRT(pmra*pmra + pmdec*pmdec) BETWEEN 0.25 AND 5.0
      AND (SQRT(pmra*pmra + pmdec*pmdec) / SQRT(sigpmra*sigpmra + sigpmdec*sigpmdec)) > 5.0
    """
    df = tap_query(IRSA_TAP_SYNC, adql, timeout=50, retries=1)
    print(f"    Patch ({ra0:5.1f}, {dec0:+5.1f}, b={glat:+5.1f}): {len(df):2d} raw hits ({time.time()-t0:.1f}s)", flush=True)
    return df


def check_simbad_detailed(ra, dec, radius_as=25.0):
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
                timeout=15,
            )
            if r.status_code == 200:
                rows = r.json().get("data", [])
                if not rows:
                    return []
                cosd = math.cos(math.radians(dec))
                out = []
                for main_id, otype, sra, sdec in rows:
                    sep = math.hypot((ra - float(sra)) * cosd * 3600.0, (dec - float(sdec)) * 3600.0)
                    out.append((sep, str(main_id), str(otype)))
                out.sort(key=lambda x: x[0])
                return out
        except Exception:
            if attempt == 0:
                time.sleep(0.8)
    return None


def vet_candidate(row):
    ra, dec = float(row["ra"]), float(row["dec"])
    pmra, pmdec = float(row["pmra"]), float(row["pmdec"])

    matches = check_simbad_detailed(ra, dec, radius_as=25.0)
    if matches is None:
        return {"status": "SIMBAD_ERR", "reason": "SIMBAD timeout"}
    bd_types = {"BD*", "BD?", "PM*", "LP*", "LM*", "V*", "**", "IR", "Y*O", "Y*?"}
    for sep, main_id, otype in matches:
        if sep <= 6.0 or otype in bd_types:
            return {"status": "KNOWN", "reason": f"{main_id} ({otype}) sep={sep:.1f}\""}

    adql_cw = f"""
    SELECT source_id, ra, dec, w2mpro
    FROM catwise_2020
    WHERE CONTAINS(POINT('ICRS', ra, dec), CIRCLE('ICRS', {ra:.6f}, {dec:.6f}, 0.002778)) = 1
    """
    cw_nb = tap_query(IRSA_TAP_SYNC, adql_cw, timeout=25, retries=2)
    if len(cw_nb) == 0:
        return {"status": "QUERY_ERR", "reason": "CatWISE self-query empty"}
    cw_nb = cw_nb.drop_duplicates(subset=["source_id"])
    if len(cw_nb) > 1:
        return {"status": "BLEND_CW", "reason": f"{len(cw_nb)} CatWISE sources within 10\""}

    # Bright star halo check within 75" (w1 < 8.5 or w2 < 8.5)
    adql_halo = f"""
    SELECT TOP 1 designation, w1mpro, w2mpro
    FROM allwise_p3as_psd
    WHERE CONTAINS(POINT('ICRS', ra, dec), CIRCLE('ICRS', {ra:.6f}, {dec:.6f}, 0.0208)) = 1
      AND (w1mpro < 8.5 OR w2mpro < 8.5)
    """
    halo = tap_query(IRSA_TAP_SYNC, adql_halo, timeout=25, retries=2)
    if len(halo) > 0:
        return {"status": "BRIGHT_HALO", "reason": f"Bright star within 75\""}

    # AllWISE check within 10"
    adql_aw = f"""
    SELECT designation, ra, dec, w2mpro
    FROM allwise_p3as_psd
    WHERE CONTAINS(POINT('ICRS', ra, dec), CIRCLE('ICRS', {ra:.6f}, {dec:.6f}, 0.002778)) = 1
    """
    aw = tap_query(IRSA_TAP_SYNC, adql_aw, timeout=25, retries=2)
    aw_shift, aw_cos = np.nan, np.nan
    aw_status = "UNDEF_IN_ALLWISE"
    if len(aw) > 1:
        return {"status": "BLEND_AW", "reason": f"{len(aw)} AllWISE sources within 10\""}
    elif len(aw) == 1:
        aw_row = aw.iloc[0]
        aw_ra, aw_dec = float(aw_row["ra"]), float(aw_row["dec"])
        cosd = math.cos(math.radians(dec))
        dra_as = (ra - aw_ra) * cosd * 3600.0
        ddec_as = (dec - aw_dec) * 3600.0
        aw_shift = math.hypot(dra_as, ddec_as)
        pm_mag = math.hypot(pmra, pmdec)
        aw_cos = (dra_as * pmra + ddec_as * pmdec) / (aw_shift * pm_mag) if (aw_shift > 0.01 and pm_mag > 0) else 0.0
        if aw_shift < 1.0 or aw_cos <= 0.70:
            return {"status": "STATIONARY_AW", "reason": f"AW shift={aw_shift:.2f}\", cos={aw_cos:.2f}"}
        aw_status = f"AW_MOVED({aw_shift:.2f}\",cos={aw_cos:.2f})"

    return {
        "status": "SURVIVOR",
        "aw_status": aw_status,
        "allwise_shift_as": round(aw_shift, 3) if not math.isnan(aw_shift) else np.nan,
        "cos_sim": round(aw_cos, 3) if not math.isnan(aw_cos) else np.nan,
    }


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


def make_candidate_cutout(row, out_path):
    ra, dec = float(row["ra"]), float(row["dec"])
    pmra, pmdec = float(row["pmra"]), float(row["pmdec"])
    im_neo4 = fetch_cutout(ra, dec, "unwise-neo4", pixscale=2.75, size=64)
    im_neo7 = fetch_cutout(ra, dec, "unwise-neo7", pixscale=2.75, size=64)
    im_opt = fetch_cutout(ra, dec, "ls-dr10", pixscale=0.5, size=128)

    fig, axes = plt.subplots(1, 3, figsize=(11.0, 3.7))
    panels = [
        (im_neo4, "unWISE NEO4 (2017-18)", 32),
        (im_neo7, "unWISE NEO7 (2020-21)", 32),
        (im_opt, "LS-DR10 Optical", 64),
    ]
    for ax, (im, title, ctr) in zip(axes, panels):
        if im is not None:
            ax.imshow(im)
        else:
            ax.text(0.5, 0.5, "No image", ha="center", va="center", transform=ax.transAxes)
        ax.axhline(ctr, color="cyan", lw=0.7, alpha=0.75)
        ax.axvline(ctr, color="cyan", lw=0.7, alpha=0.75)
        ax.set_title(title, fontsize=9)
        ax.axis("off")

    pm_tot = math.hypot(pmra, pmdec)
    if pm_tot > 0:
        dx = -pmra / pm_tot * 10.0
        dy = -pmdec / pm_tot * 10.0
        axes[1].annotate(
            "", xy=(32 + dx, 32 + dy), xytext=(32, 32),
            arrowprops=dict(arrowstyle="->", color="yellow", lw=1.5),
        )

    w1w2_s = f"{row['w1_w2']:.2f}" if pd.notna(row["w1_w2"]) else "W1-drop"
    fig.suptitle(
        f"{row['source_name']} | RA={ra:.5f}, Dec={dec:.5f} | W2={row['w2mpro']:.2f} (SNR={row['w2snr']:.1f}), W1-W2={w1w2_s}\n"
        f"PM={row['pm_tot_mas']:.0f} mas/yr (SNR={row['pm_snr']:.1f}) | {row['aw_status']}",
        fontsize=9.0,
    )
    plt.tight_layout()
    plt.savefig(out_path, dpi=140)
    plt.close(fig)


def main():
    t0 = time.time()
    patches = build_deep_south_patches()
    print(f"[1/4] Round 2B Deep South: Sweeping {len(patches)} cones (Dec -60..-42, W2=15.5-17.0, W1-W2>1.5/drop, PM>250, SNR>5, cc_flags=0000)...", flush=True)

    dfs = []
    with ThreadPoolExecutor(max_workers=8) as ex:
        futs = [ex.submit(query_one_patch, p) for p in patches]
        for fut in as_completed(futs):
            d = fut.result()
            if len(d) > 0:
                dfs.append(d)

    if not dfs:
        print("No raw hits returned.")
        return

    df = pd.concat(dfs, ignore_index=True).drop_duplicates(subset=["source_id"])
    df.to_csv(os.path.join(OUT_DIR, "raw_deep_south_hits.csv"), index=False)
    for col in ("ra", "dec", "glat", "w1mpro", "w2mpro", "w2snr", "pmra", "pmdec", "sigpmra", "sigpmdec"):
        df[col] = pd.to_numeric(df[col], errors="coerce")
    df = df[df["glat"].abs() > 20.0].copy()
    df["w1_w2"] = df["w1mpro"] - df["w2mpro"]
    df["pm_tot_mas"] = np.hypot(df["pmra"], df["pmdec"]) * 1000.0
    df["pm_snr"] = np.hypot(df["pmra"], df["pmdec"]) / np.hypot(df["sigpmra"], df["sigpmdec"])
    df["sort_color"] = df["w1_w2"].fillna(4.0)
    df = df.sort_values(["sort_color", "pm_snr"], ascending=[False, False]).reset_index(drop=True)

    print(f"[2/4] Vetting {len(df)} unique Deep South faint CatWISE candidates...", flush=True)

    counts = {}
    survivors = []
    known_list = []
    with ThreadPoolExecutor(max_workers=8) as ex:
        fut_map = {ex.submit(vet_candidate, row): row for _, row in df.iterrows()}
        for fut in as_completed(fut_map):
            row = fut_map[fut]
            res = fut.result()
            st = res["status"]
            counts[st] = counts.get(st, 0) + 1
            if st == "KNOWN":
                known_list.append({"source_name": row["source_name"], "w2mpro": row["w2mpro"], "w1_w2": row["w1_w2"], "pm_tot_mas": row["pm_tot_mas"], "simbad": res["reason"]})
                print(f"    [KNOWN] {row['source_name']} | W2={row['w2mpro']:.2f}, W1-W2={row['w1_w2']:.2f}, PM={row['pm_tot_mas']:.0f} -> {res['reason']}", flush=True)
            elif st == "SURVIVOR":
                rdict = row.to_dict()
                rdict.update({k: v for k, v in res.items() if k != "status"})
                rdict["wiseview_url"] = wiseview_url(float(row["ra"]), float(row["dec"]))
                survivors.append(rdict)
                w1w2_s = f"{row['w1_w2']:.2f}" if pd.notna(row["w1_w2"]) else "W1-drop"
                print(
                    f"    [SURVIVOR!] {row['source_name']} | RA={row['ra']:.5f}, Dec={row['dec']:.5f} | "
                    f"W2={row['w2mpro']:.2f} (SNR={row['w2snr']:.1f}), W1-W2={w1w2_s}, PM={row['pm_tot_mas']:.0f} mas/yr (SNR={row['pm_snr']:.1f}) | {res['aw_status']}",
                    flush=True,
                )

    print(f"[3/4] Done in {time.time()-t0:.1f}s! Breakdown: {counts}", flush=True)
    if known_list:
        pd.DataFrame(known_list).to_csv(os.path.join(OUT_DIR, "recovered_known_deep_south.csv"), index=False)

    if not survivors:
        print("No Deep South survivors.")
        return

    surv_df = pd.DataFrame(survivors)
    surv_df["has_aw_move"] = surv_df["allwise_shift_as"].notna().astype(int)
    surv_df = surv_df.sort_values(["has_aw_move", "sort_color", "pm_snr"], ascending=[False, False, False]).reset_index(drop=True)
    surv_df.to_csv(os.path.join(OUT_DIR, "deep_south_survivors.csv"), index=False)
    for idx, r in surv_df.head(12).iterrows():
        sname = str(r["source_name"]).strip().replace(" ", "_")
        make_candidate_cutout(r, os.path.join(CUTOUT_DIR, f"{idx+1:02d}_{sname}.png"))
    print(f"[4/4] Saved {len(surv_df)} Deep South survivors & cutouts in {OUT_DIR}", flush=True)


if __name__ == "__main__":
    main()
