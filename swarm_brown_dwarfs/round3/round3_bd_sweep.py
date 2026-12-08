#!/usr/bin/env python3
"""
Brown Dwarf Hunter — Round 3 Intermediate Galactic Latitude Sweep (Swarm Worker: brown-dwarfs)
Targets less-mined intermediate galactic latitudes (12 deg < |glat| < 24 deg, outer Galaxy l=60..288 deg)
across 40 non-overlapping 3-deg cones on IRSA TAP catwise_2020:
  - W2 = 14.5 to 16.5, w2snr > 12
  - W1 - W2 > 1.8 OR W1 dropout (w1mpro IS NULL)
  - PM > 300 mas/yr (0.30 to 5.0 arcsec/yr), PM SNR > 6.5, sigpm < 0.08
  - ab_flags = '00', cc_flags = '0000', nb = 1
Strict anti-blend & novelty filters:
  1. NOT IN SIMBAD via Harvard SIMBAD TAP (25" smart check)
  2. 0 CatWISE2020 neighbors within 10"
  3. Bright-star halo rejection (no AllWISE W1/W2 < 8.5 within 70")
  4. IRSA allwise_p3as_psd check: if detected within 10", require aligned shift >= 1.0" & cos_sim > 0.72
     and 0 other AllWISE neighbors within 10" (also checks 20" if fast mover > 1.5"/yr)
  5. Downloads unWISE NEO4, unWISE NEO7, and LS-DR10 cutouts + WiseView URLs for all survivors.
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

OUT_DIR = "/Users/a2251/.gemini/antigravity/scratch/astro-hunter/swarm_brown_dwarfs/round3"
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


def build_round3_patches():
    """
    40 clean non-overlapping 3-deg cones at intermediate galactic latitudes (b = +/-18 deg,
    so every cone spans 15..21 deg, strictly inside 12 < |glat| < 24 deg), avoiding the
    crowded Galactic Center (using outer Galaxy l = 60..288 deg spaced by 12 deg).
    """
    patches = []
    longs = list(range(60, 290, 12))  # 20 longitudes
    for b_deg in (+18.0, -18.0):
        for l_deg in longs:
            c = SkyCoord(l=float(l_deg) * u.deg, b=float(b_deg) * u.deg, frame="galactic").icrs
            patches.append((round(c.ra.deg, 4), round(c.dec.deg, 4), 3.0, float(l_deg), float(b_deg)))
    return patches


def query_one_patch(patch):
    ra0, dec0, rad, l_deg, b_deg = patch
    t0 = time.time()
    adql = f"""
    SELECT TOP 100
        source_id, source_name, ra, dec, glat,
        w1mpro, w2mpro, w2snr,
        pmra, pmdec, sigpmra, sigpmdec
    FROM catwise_2020
    WHERE CONTAINS(POINT('ICRS', ra, dec), CIRCLE('ICRS', {ra0}, {dec0}, {rad})) = 1
      AND w2mpro BETWEEN 14.5 AND 16.5
      AND w2snr > 12.0
      AND (w1mpro IS NULL OR (w1mpro - w2mpro) > 1.8)
      AND ab_flags = '00'
      AND cc_flags = '0000'
      AND nb = 1
      AND sigpmra < 0.08 AND sigpmdec < 0.08
      AND SQRT(pmra*pmra + pmdec*pmdec) BETWEEN 0.30 AND 5.0
      AND (SQRT(pmra*pmra + pmdec*pmdec) / SQRT(sigpmra*sigpmra + sigpmdec*sigpmdec)) > 6.5
    """
    df = tap_query(IRSA_TAP_SYNC, adql, timeout=55, retries=1)
    print(f"    Patch (l={l_deg:5.1f}, b={b_deg:+5.1f} -> RA={ra0:6.2f}, Dec={dec0:+6.2f}): {len(df):2d} raw hits ({time.time()-t0:.1f}s)", flush=True)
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

    # 1. Harvard SIMBAD check (25" smart check)
    matches = check_simbad_detailed(ra, dec, radius_as=25.0)
    if matches is None:
        return {"status": "SIMBAD_ERR", "reason": "SIMBAD timeout"}
    bd_types = {"BD*", "BD?", "PM*", "LP*", "LM*", "V*", "**", "IR", "Y*O", "Y*?", "WD*", "WD?"}
    for sep, main_id, otype in matches:
        if sep <= 6.0 or otype in bd_types:
            return {"status": "KNOWN", "reason": f"{main_id} ({otype}) sep={sep:.1f}\""}

    # 2. CatWISE2020 10" anti-blend neighbor check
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

    # 3. Bright-star halo rejection (W1/W2 < 8.5 within 70")
    adql_halo = f"""
    SELECT TOP 1 designation, w1mpro, w2mpro
    FROM allwise_p3as_psd
    WHERE CONTAINS(POINT('ICRS', ra, dec), CIRCLE('ICRS', {ra:.6f}, {dec:.6f}, 0.01944)) = 1
      AND (w1mpro < 8.5 OR w2mpro < 8.5)
    """
    halo = tap_query(IRSA_TAP_SYNC, adql_halo, timeout=25, retries=2)
    if len(halo) > 0:
        return {"status": "BRIGHT_HALO", "reason": "Bright star (<8.5 mag) within 70\""}

    # 4. IRSA AllWISE check within 10"
    adql_aw = f"""
    SELECT designation, ra, dec, w2mpro
    FROM allwise_p3as_psd
    WHERE CONTAINS(POINT('ICRS', ra, dec), CIRCLE('ICRS', {ra:.6f}, {dec:.6f}, 0.002778)) = 1
    """
    aw = tap_query(IRSA_TAP_SYNC, adql_aw, timeout=25, retries=2)
    aw_shift, aw_cos = np.nan, np.nan
    aw_desig = ""
    aw_status = "UNDEF_IN_ALLWISE"
    if len(aw) > 1:
        return {"status": "BLEND_AW", "reason": f"{len(aw)} AllWISE sources within 10\""}
    elif len(aw) == 1:
        aw_row = aw.iloc[0]
        aw_desig = str(aw_row["designation"]).strip()
        aw_ra, aw_dec = float(aw_row["ra"]), float(aw_row["dec"])
        cosd = math.cos(math.radians(dec))
        dra_as = (ra - aw_ra) * cosd * 3600.0
        ddec_as = (dec - aw_dec) * 3600.0
        aw_shift = math.hypot(dra_as, ddec_as)
        pm_mag = math.hypot(pmra, pmdec)
        aw_cos = (dra_as * pmra + ddec_as * pmdec) / (aw_shift * pm_mag) if (aw_shift > 0.01 and pm_mag > 0) else 0.0
        if aw_shift < 1.0 or aw_cos <= 0.72:
            return {"status": "STATIONARY_AW", "reason": f"AW shift={aw_shift:.2f}\", cos={aw_cos:.2f}"}
        aw_status = f"AW_MOVED({aw_shift:.2f}\",cos={aw_cos:.2f})"
    else:
        # Check 20" in AllWISE in case of an ultra-fast mover (PM > 1.5"/yr)
        pm_mag = math.hypot(pmra, pmdec)
        if pm_mag > 1.5:
            adql_aw20 = f"""
            SELECT designation, ra, dec, w2mpro
            FROM allwise_p3as_psd
            WHERE CONTAINS(POINT('ICRS', ra, dec), CIRCLE('ICRS', {ra:.6f}, {dec:.6f}, 0.005556)) = 1
            """
            aw20 = tap_query(IRSA_TAP_SYNC, adql_aw20, timeout=25, retries=2)
            cosd = math.cos(math.radians(dec))
            for _, aw_row in aw20.iterrows():
                aw_ra, aw_dec = float(aw_row["ra"]), float(aw_row["dec"])
                dra_as = (ra - aw_ra) * cosd * 3600.0
                ddec_as = (dec - aw_dec) * 3600.0
                sh = math.hypot(dra_as, ddec_as)
                cs = (dra_as * pmra + ddec_as * pmdec) / (sh * pm_mag) if sh > 0.01 else 0.0
                if sh >= 5.0 and cs > 0.85:
                    aw_shift, aw_cos = sh, cs
                    aw_desig = str(aw_row["designation"]).strip()
                    aw_status = f"AW_FAST({sh:.2f}\",cos={cs:.2f})"
                    break

    return {
        "status": "SURVIVOR",
        "aw_desig": aw_desig,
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
            ax.text(0.5, 0.5, "Outside LS-DR10 / NA", ha="center", va="center", transform=ax.transAxes)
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
        f"{row['source_name']} | RA={ra:.5f}, Dec={dec:.5f} (b={row['glat']:+.1f} deg)\n"
        f"W2={row['w2mpro']:.2f} (SNR={row['w2snr']:.1f}), W1-W2={w1w2_s} | PM={row['pm_tot_mas']:.0f} mas/yr (SNR={row['pm_snr']:.1f}) | {row['aw_status']}",
        fontsize=9.0,
    )
    plt.tight_layout()
    plt.savefig(out_path, dpi=140)
    plt.close(fig)


def main():
    t0 = time.time()
    patches = build_round3_patches()
    print(f"[1/4] Round 3: Sweeping {len(patches)} intermediate-lat 3-deg cones (12<|b|<24 deg, W2=14.5-16.5, W1-W2>1.8/drop, PM>300, SNR>6.5, 8 threads)...", flush=True)

    dfs = []
    with ThreadPoolExecutor(max_workers=8) as ex:
        futs = [ex.submit(query_one_patch, p) for p in patches]
        for fut in as_completed(futs):
            d = fut.result()
            if len(d) > 0:
                dfs.append(d)

    if not dfs:
        print("No raw CatWISE hits returned.")
        return

    df = pd.concat(dfs, ignore_index=True).drop_duplicates(subset=["source_id"])
    df.to_csv(os.path.join(OUT_DIR, "raw_catwise_hits.csv"), index=False)
    for col in ("ra", "dec", "glat", "w1mpro", "w2mpro", "w2snr", "pmra", "pmdec", "sigpmra", "sigpmdec"):
        df[col] = pd.to_numeric(df[col], errors="coerce")
    df = df[(df["glat"].abs() > 12.0) & (df["glat"].abs() < 24.0)].copy()
    df["w1_w2"] = df["w1mpro"] - df["w2mpro"]
    df["pm_tot_mas"] = np.hypot(df["pmra"], df["pmdec"]) * 1000.0
    df["pm_snr"] = np.hypot(df["pmra"], df["pmdec"]) / np.hypot(df["sigpmra"], df["sigpmdec"])
    df["sort_color"] = df["w1_w2"].fillna(4.5)
    df = df.sort_values(["sort_color", "pm_snr"], ascending=[False, False]).reset_index(drop=True)

    print(f"[2/4] Vetting {len(df)} unique intermediate-lat CatWISE candidates (SIMBAD, 10\" neighbors, bright-star halo, AllWISE shift)...", flush=True)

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
                w1w2_s = f"{row['w1_w2']:.2f}" if pd.notna(row["w1_w2"]) else "W1-drop"
                known_list.append({
                    "source_name": row["source_name"], "ra": row["ra"], "dec": row["dec"],
                    "glat": row["glat"], "w2mpro": row["w2mpro"], "w1_w2": row["w1_w2"],
                    "pm_tot_mas": row["pm_tot_mas"], "simbad": res["reason"],
                })
                print(f"    [KNOWN] {row['source_name']} | W2={row['w2mpro']:.2f}, W1-W2={w1w2_s}, PM={row['pm_tot_mas']:.0f} -> {res['reason']}", flush=True)
            elif st == "SURVIVOR":
                rdict = row.to_dict()
                rdict.update({k: v for k, v in res.items() if k != "status"})
                rdict["wiseview_url"] = wiseview_url(float(row["ra"]), float(row["dec"]))
                survivors.append(rdict)
                w1w2_s = f"{row['w1_w2']:.2f}" if pd.notna(row["w1_w2"]) else "W1-drop"
                print(
                    f"    [SURVIVOR!] {row['source_name']} | RA={row['ra']:.5f}, Dec={row['dec']:.5f} (b={row['glat']:+.1f}) | "
                    f"W2={row['w2mpro']:.2f} (SNR={row['w2snr']:.1f}), W1-W2={w1w2_s}, PM={row['pm_tot_mas']:.0f} mas/yr (SNR={row['pm_snr']:.1f}) | {res['aw_status']}",
                    flush=True,
                )

    print(f"[3/4] Vetting complete in {time.time()-t0:.1f}s! Breakdown: {counts}", flush=True)

    if known_list:
        pd.DataFrame(known_list).to_csv(os.path.join(OUT_DIR, "recovered_known_bds.csv"), index=False)

    if not survivors:
        # Write header-only CSV
        pd.DataFrame(columns=["source_id", "source_name", "ra", "dec", "glat", "w1mpro", "w2mpro", "w2snr", "pmra", "pmdec", "w1_w2", "pm_tot_mas", "pm_snr", "aw_status", "allwise_shift_as", "cos_sim", "wiseview_url"]).to_csv(
            os.path.join(OUT_DIR, "round3_survivors.csv"), index=False
        )
        print("No survivors found.")
        return

    surv_df = pd.DataFrame(survivors)
    surv_df["has_aw_move"] = surv_df["allwise_shift_as"].notna().astype(int)
    surv_df = surv_df.sort_values(
        ["has_aw_move", "sort_color", "pm_snr"], ascending=[False, False, False]
    ).reset_index(drop=True)

    csv_path = os.path.join(OUT_DIR, "round3_survivors.csv")
    surv_df.to_csv(csv_path, index=False)
    print(f"[4/4] Saved {len(surv_df)} survivors to {csv_path}. Rendering cutouts...", flush=True)

    for idx, r in surv_df.head(15).iterrows():
        sname = str(r["source_name"]).strip().replace(" ", "_")
        make_candidate_cutout(r, os.path.join(CUTOUT_DIR, f"{idx+1:02d}_{sname}.png"))

    print(f"    Done! Cutouts saved in {CUTOUT_DIR}", flush=True)


if __name__ == "__main__":
    main()
