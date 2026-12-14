#!/usr/bin/env python3
"""
Wave 3 Exoplanet Swarm — Angle B: Sectors 60–99 Unpromoted SPOC TCE Rescue
with Mandatory Gaia Single-Star Gate + >=2-Sector TESS Confirmation + TPF < 0.50 px!
Work dir: /Users/a2251/.gemini/antigravity/scratch/astro-hunter/swarm_tess_planets/wave3_s60_s99_tce/

Upgrades over Angle 3 (S100–S109):
1. Completely disjoint sector range: TESS Sectors 60–99 (up to 20 newest single-sector TCE CSVs in [60, 99]).
2. Excludes all ExoFOP TOIs & cTOIs (live CSV download).
3. Planet-like DV-clean cuts: 0.5 < Rp < 14 Re, SNR >= 9.0, P in 0.5–25 d, R* < 1.4 Rsun,
   clean SPOC DV metrics (robstat, odd/even, secondary, centroid, impact, FAP).
4. Discovery-sector 2-min SPOC LC vetting: CROWDSAP > 0.80, |bkg_sig| < 3.0, SAP/PDC match,
   odd/even < 3.0 sig, secondary < 3.5 sig, mom_dr_sig < 4.0, U-shape V <= 1.50.
5. Mandatory Gaia DR3 single-star gate BEFORE heavy TPF downloads:
   RUWE < 1.25 AND non_single_star == 0 (catches binaries like TIC 63448792!).
6. Mandatory Harvard SIMBAD + NASA Exoplanet Archive (pscomppars) + ExoFOP novelty check.
7. Mandatory >= 2-sector TESS SPOC confirmation: queries MAST for other SPOC 2-min sectors
   and requires SNR >= 4.0 & consistent depth (0.4x–2.2x) in at least 1 other independent sector!
8. Mandatory inline TPF Out-minus-In difference-image centroid offset < 0.50 px (ON-TARGET).
9. Strict socket.setdefaulttimeout(25), streaming download deadlines, and incremental CSV saving!

2026-12 eclipsing-binary hardening (discovery_pipeline/common/eb_guards.py): per-star TCE sibling
check before the depth/radius cuts, SPOC weak-secondary + centroid-significance gates, whole-orbit
secondary search, and a TPF centroid with bootstrap errors plus a Gaia neighbour comparison.
"""

import os
import re
import json
import time
import socket
import argparse
import warnings
from io import BytesIO, StringIO
from concurrent.futures import ThreadPoolExecutor, as_completed

socket.setdefaulttimeout(25)
os.environ.setdefault("MPLCONFIGDIR", "/tmp/mplconfig_w3_s60_s99")
warnings.filterwarnings("ignore")

import sys

import numpy as np
import pandas as pd
import requests
from requests.adapters import HTTPAdapter
from astropy.io import fits
from astropy.wcs import WCS
from scipy.signal import savgol_filter
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

OUT_DIR = os.environ.get("W3_S60_OUT_DIR", os.path.dirname(os.path.abspath(__file__)))
_REPO_ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
if _REPO_ROOT not in sys.path:
    sys.path.insert(0, _REPO_ROOT)
from discovery_pipeline.common import eb_guards  # noqa: E402

SHORTLIST_VERSION = "eb-guards-1"
PLOT_DIR = os.path.join(OUT_DIR, "plots")
CACHE_DIR = os.path.join(OUT_DIR, "tce_csv_cache")
os.makedirs(PLOT_DIR, exist_ok=True)
os.makedirs(CACHE_DIR, exist_ok=True)

TCE_INDEX_URL = "https://archive.stsci.edu/missions/tess/catalogs/tce/"
EXOFOP_TOI_URL = "https://exofop.ipac.caltech.edu/tess/download_toi.php?sort=id&output=csv"
EXOFOP_CTOI_URL = "https://exofop.ipac.caltech.edu/tess/download_ctoi.php?sort=id&output=csv"
SIMBAD_TAP = "https://simbad.harvard.edu/simbad/sim-tap/sync"
GAIA_ESA_TAP = "https://gea.esac.esa.int/tap-server/tap/sync"
VIZIER_TAP = "https://tapvizier.cds.unistra.fr/TAPVizieR/tap/sync"
NEA_TAP = "https://exoplanetarchive.ipac.caltech.edu/TAP/sync"
MAST_INVOKE_URL = "https://mast.stsci.edu/api/v0/invoke"

MAX_WORKERS = 8

BAD_SIMBAD_OTYPES = {
    "EB*", "Algol", "betaLyr", "WUMa", "V*", "RR*", "Cep", "PulsV*",
    "Pl", "Planet", "CV*", "CataclyV*", "SB*", "LP*", "LPV*", "Mi*", "EllipVar",
    "EclBin", "SpectroscopicBinary", "Nova", "WD*", "BY*", "RS*", "RotV*", "TT*", "Y*O",
}


def make_session(pool_size=12):
    sess = requests.Session()
    adapter = HTTPAdapter(pool_connections=pool_size, pool_maxsize=pool_size, max_retries=1)
    sess.mount("https://", adapter)
    sess.mount("http://", adapter)
    sess.headers.update({"User-Agent": "astro-hunter-w3-s60-s99/1.0"})
    return sess


def safe_get_bytes(sess, url, connect_timeout=10, read_timeout=20, max_total_sec=35):
    deadline = time.monotonic() + max_total_sec
    with sess.get(url, timeout=(connect_timeout, read_timeout), stream=True) as r:
        r.raise_for_status()
        buf = bytearray()
        for chunk in r.iter_content(chunk_size=65536):
            if chunk:
                buf.extend(chunk)
            if time.monotonic() > deadline:
                raise TimeoutError(f"Download exceeded {max_total_sec}s wall-clock deadline")
        return bytes(buf)


def _flt(val):
    try:
        v = float(val)
        return v if np.isfinite(v) else np.nan
    except (TypeError, ValueError):
        return np.nan


def pick_col(columns, candidates):
    lower_map = {c.lower().strip(): c for c in columns}
    for cand in candidates:
        cl = cand.lower()
        if cl in lower_map:
            return lower_map[cl]
    for cand in candidates:
        cl = cand.lower()
        if len(cl) <= 3:
            pat = rf"(?:^|_){re.escape(cl)}(?:$|_)"
            for col_l, orig in lower_map.items():
                if re.search(pat, col_l):
                    return orig
        else:
            for col_l, orig in lower_map.items():
                if cl in col_l:
                    return orig
    return None


def fetch_known_exofop_tics(sess):
    print("[1/6] Fetching ExoFOP-TESS TOI & cTOI exclusion lists...", flush=True)
    known = set()
    for name, url in [("TOI", EXOFOP_TOI_URL), ("cTOI", EXOFOP_CTOI_URL)]:
        # Fail closed: running without a list lets known TOIs crowd the shortlist.
        last_err, tics = None, None
        for attempt in range(3):
            try:
                r = sess.get(url, timeout=(15, 120))
                r.raise_for_status()
                df = pd.read_csv(StringIO(r.text))
                tic_col = next((c for c in df.columns if "TIC" in c.upper()), None)
                tics = set(pd.to_numeric(df[tic_col], errors="coerce").dropna().astype(int)) if tic_col else set()
                if len(tics) >= 1000:
                    break
                last_err, tics = f"only {len(tics)} TICs", None
            except Exception as e:
                last_err = e
            time.sleep(5 * (attempt + 1))
        if tics is None:
            raise RuntimeError(f"could not load the ExoFOP {name} list ({last_err}); refusing to run without it")
        known.update(tics)
        print(f"    Loaded {len(tics)} {name} TIC IDs.", flush=True)
    print(f"    Total excluded ExoFOP TOI/cTOI TICs: {len(known)}", flush=True)
    return known


def discover_s60_s99_tce_csvs(sess, min_sec=60, max_sec=99, max_sectors=20):
    print(f"[2/6] Fetching MAST SPOC TCE directory for Sectors {min_sec}–{max_sec}...", flush=True)
    r = sess.get(TCE_INDEX_URL, timeout=(10, 25))
    r.raise_for_status()
    hrefs = re.findall(r'href=["\']([^"\']+\.csv)["\']', r.text, flags=re.IGNORECASE)
    if not hrefs:
        hrefs = re.findall(r'(tess\S+\.csv)', r.text, flags=re.IGNORECASE)

    single_by_sec = {}
    for h in hrefs:
        fname = h.split("/")[-1]
        if "tce" not in fname.lower():
            continue
        url = h if h.startswith("http") else (TCE_INDEX_URL.rstrip("/") + "/" + fname.lstrip("/"))
        secs = [int(s) for s in re.findall(r"-s(\d{4})", fname, flags=re.IGNORECASE)]
        if not secs:
            secs = [int(s) for s in re.findall(r"s(\d{4})", fname, flags=re.IGNORECASE)]
        if not secs:
            continue
        if len(secs) == 1 or (len(secs) >= 2 and secs[0] == secs[1]):
            sec = secs[0]
            if min_sec <= sec <= max_sec:
                if sec not in single_by_sec or fname > single_by_sec[sec][0]:
                    single_by_sec[sec] = (fname, url)

    chosen_secs = sorted(single_by_sec.keys(), reverse=True)[:max_sectors]
    print(f"    Found {len(single_by_sec)} single-sector TCE CSVs in S{min_sec}–S{max_sec}; selected newest {len(chosen_secs)}: {chosen_secs}", flush=True)
    return [(sec, single_by_sec[sec][0], single_by_sec[sec][1]) for sec in chosen_secs]


def load_and_filter_tce_tables(sess, selected_csvs, known_tics):
    print(f"[3/6] Downloading & filtering {len(selected_csvs)} SPOC TCE CSVs...", flush=True)
    frames = []
    raw_frames = []
    for sec, fname, url in selected_csvs:
        local_path = os.path.join(CACHE_DIR, fname)
        try:
            if os.path.exists(local_path) and os.path.getsize(local_path) > 1000:
                df = pd.read_csv(local_path, comment="#", low_memory=False)
            else:
                raw = safe_get_bytes(sess, url, connect_timeout=10, read_timeout=25, max_total_sec=40)
                with open(local_path, "wb") as fh:
                    fh.write(raw)
                df = pd.read_csv(BytesIO(raw), comment="#", low_memory=False)
        except Exception as e:
            print(f"    Warning: failed loading S{sec} ({fname}): {e}", flush=True)
            continue
        if df.empty:
            continue

        cols = list(df.columns)
        c_tic = pick_col(cols, ["ticid", "tic_id", "tic"])
        c_pnum = pick_col(cols, ["tce_plnt_num", "plnt_num", "planet_num"])
        c_per = pick_col(cols, ["tce_period", "period"])
        c_t0 = pick_col(cols, ["tce_time0bt", "tce_time0bk", "tce_time0", "epoch"])
        c_dur = pick_col(cols, ["tce_duration", "duration"])
        c_dep = pick_col(cols, ["tce_depth", "depth"])
        c_snr = pick_col(cols, ["tce_model_snr", "tce_max_mult_ev", "mes", "snr"])
        c_prad = pick_col(cols, ["tce_prad", "prad"])
        c_srad = pick_col(cols, ["tce_sradius", "sradius", "rad"])
        c_steff = pick_col(cols, ["tce_steff", "steff", "teff"])
        c_tmag = pick_col(cols, ["tce_tmag", "tmag", "tessmag"])
        c_ra = pick_col(cols, ["ra", "ra_deg", "tce_ra"])
        c_dec = pick_col(cols, ["dec", "dec_deg", "tce_dec"])
        c_rob = pick_col(cols, ["tce_robstat", "robstat"])
        c_oe = pick_col(cols, ["tce_bin_oedp_stat", "oedp_stat"])
        c_dicco = pick_col(cols, ["tce_dicco_msky", "tce_dikco_msky"])
        c_dicco_err = pick_col(cols, ["tce_dicco_msky_err", "tce_dikco_msky_err"])
        c_wst_dep = pick_col(cols, ["wst_depth"])
        c_wst_rob = pick_col(cols, ["wst_robstat"])
        c_imp = pick_col(cols, ["tce_impact", "impact"])
        c_fap = pick_col(cols, ["tce_boot_fap", "boot_fap"])
        c_alb = pick_col(cols, ["tce_albedo_stat", "albedo_stat"])

        if not (c_tic and c_per and c_t0 and c_dur and c_dep and c_snr):
            continue

        def _num(col_name):
            return pd.to_numeric(df[col_name], errors="coerce") if (col_name and col_name in df.columns) else pd.Series(np.nan, index=df.index)

        sub = pd.DataFrame({
            "tic": pd.to_numeric(df[c_tic], errors="coerce"),
            "sector": sec,
            "tce_plnt_num": _num(c_pnum).fillna(1).astype(int),
            "tce_period": _num(c_per),
            "tce_time0bt": _num(c_t0),
            "tce_duration_hr": _num(c_dur),
            "tce_depth_ppm": _num(c_dep),
            "tce_model_snr": _num(c_snr),
            "tce_prad": _num(c_prad),
            "tce_sradius": _num(c_srad),
            "tce_steff": _num(c_steff),
            "tce_tmag": _num(c_tmag),
            "tce_ra": _num(c_ra),
            "tce_dec": _num(c_dec),
            "tce_robstat": _num(c_rob),
            "tce_oedp_stat": _num(c_oe),
            "tce_dicco_msky": _num(c_dicco),
            "tce_dicco_msky_err": _num(c_dicco_err),
            "wst_depth": _num(c_wst_dep),
            "wst_robstat": _num(c_wst_rob),
            "tce_impact": _num(c_imp),
            "tce_boot_fap": _num(c_fap),
            "tce_albedo_stat": _num(c_alb),
        })

        med_dep = sub["tce_depth_ppm"].median()
        if np.isfinite(med_dep) and 0 < med_dep < 1.0:
            sub["tce_depth_ppm"] *= 1e6
        med_t0 = sub["tce_time0bt"].median()
        if np.isfinite(med_t0) and med_t0 > 2400000.0:
            sub["tce_time0bt"] -= 2457000.0

        need_prad = sub["tce_prad"].isna() & sub["tce_sradius"].notna() & (sub["tce_depth_ppm"] > 0)
        sub.loc[need_prad, "tce_prad"] = (
            sub.loc[need_prad, "tce_sradius"] * np.sqrt(sub.loc[need_prad, "tce_depth_ppm"] * 1e-6) * 109.076
        )

        sub = sub.dropna(subset=["tic", "tce_period", "tce_time0bt", "tce_duration_hr", "tce_depth_ppm", "tce_model_snr"])
        sub["tic"] = sub["tic"].astype(int)
        # Keep EVERY TCE (before any cut) for the per-star eclipsing-binary sibling check.
        raw_frames.append(pd.DataFrame({
            "tic": sub["tic"].to_numpy(),
            "span": f"s{sec:04d}",
            "plnt_num": sub["tce_plnt_num"].to_numpy(),
            "period": sub["tce_period"].to_numpy(),
            "epoch": sub["tce_time0bt"].to_numpy(),
            "duration_hr": sub["tce_duration_hr"].to_numpy(),
            "depth_ppm": sub["tce_depth_ppm"].to_numpy(),
        }))
        sub = sub[~sub["tic"].isin(known_tics)]

        # Physical & DV-clean cuts per #142
        m = (
            (sub["tce_model_snr"] >= 9.0)
            & (sub["tce_depth_ppm"] >= 200.0)
            & (sub["tce_depth_ppm"] <= 25000.0)
            & (sub["tce_period"] >= 0.5)
            & (sub["tce_period"] <= 25.0)
            & (sub["tce_duration_hr"] >= 0.4)
            & (sub["tce_duration_hr"] <= 14.0)
            & (sub["tce_prad"].isna() | ((sub["tce_prad"] > 0.5) & (sub["tce_prad"] < 14.0)))
            & (sub["tce_sradius"].isna() | ((sub["tce_sradius"] > 0.05) & (sub["tce_sradius"] < 1.4)))
            & (sub["tce_robstat"].isna() | (sub["tce_robstat"] >= 7.0))
            & (sub["tce_oedp_stat"].isna() | (sub["tce_oedp_stat"].abs() < 3.0))
            & (sub["tce_impact"].isna() | (sub["tce_impact"] < 0.90))
            & (sub["tce_boot_fap"].isna() | (sub["tce_boot_fap"] < 1e-4))
            & (sub["tce_albedo_stat"].isna() | (sub["tce_albedo_stat"] < 3.5))
        )
        # DV centroid by size OR significance, and SPOC's whole-orbit weak-secondary test.
        cent_bad = np.array([
            bool(eb_guards.dv_centroid_flag(o, e, max_arcsec=15.0))
            for o, e in zip(sub["tce_dicco_msky"].to_numpy(), sub["tce_dicco_msky_err"].to_numpy())
        ], dtype=bool)
        wst_bad = np.array([
            bool(eb_guards.weak_secondary_flag(d, w, r))
            for d, w, r in zip(sub["tce_depth_ppm"].to_numpy(), sub["wst_depth"].to_numpy(), sub["wst_robstat"].to_numpy())
        ], dtype=bool)
        sub = sub[m & ~cent_bad & ~wst_bad]
        if not sub.empty:
            frames.append(sub)

    if not frames:
        return pd.DataFrame()

    all_df = pd.concat(frames, ignore_index=True)

    # Eclipsing-binary sibling check against the UNCUT TCE tables of every loaded sector.
    raw_all = pd.concat(raw_frames, ignore_index=True)
    cand_view = pd.DataFrame({
        "tic": all_df["tic"], "span": all_df["sector"].map(lambda v: f"s{int(v):04d}"),
        "plnt_num": all_df["tce_plnt_num"], "period": all_df["tce_period"], "epoch": all_df["tce_time0bt"],
        "duration_hr": all_df["tce_duration_hr"], "depth_ppm": all_df["tce_depth_ppm"],
    })
    eb_reasons = eb_guards.sibling_reject_reasons(cand_view, raw_all)
    eb_mask = eb_reasons != ""
    all_df.loc[eb_mask].assign(eb_reason=eb_reasons[eb_mask]).to_csv(
        os.path.join(OUT_DIR, "eb_sibling_rejects_s60_s99.csv"), index=False
    )
    bad_tics = set(all_df.loc[eb_mask, "tic"])
    print(f"    EB sibling check: rejected {int(eb_mask.sum())} TCEs on {len(bad_tics)} stars", flush=True)
    all_df = all_df[~all_df["tic"].isin(bad_tics)].reset_index(drop=True)
    if all_df.empty:
        return all_df

    # Count how many distinct S60-S99 sectors each TIC triggered a clean TCE in!
    sec_counts = all_df.groupby("tic")["sector"].nunique().rename("n_tce_sectors_s60_99")
    all_df = all_df.merge(sec_counts, on="tic", how="left")

    # Sort: multi-sector TCE repeats FIRST, then highest SNR, deduplicate by TIC
    all_df = all_df.sort_values(
        by=["n_tce_sectors_s60_99", "tce_model_snr"],
        ascending=[False, False],
    ).drop_duplicates(subset=["tic"]).reset_index(drop=True)
    all_df["shortlist_version"] = SHORTLIST_VERSION

    print(
        f"    Total unique DV-clean unpromoted TCEs in S60–S99: {len(all_df)} "
        f"({int((all_df['n_tce_sectors_s60_99'] >= 2).sum())} repeated across >=2 S60-S99 TCE tables!)",
        flush=True,
    )
    return all_df


def fetch_sector_url_map(sess, sector, kind="lc"):
    url = f"https://archive.stsci.edu/missions/tess/download_scripts/sector/tesscurl_sector_{sector}_{kind}.sh"
    try:
        raw = safe_get_bytes(sess, url, connect_timeout=10, read_timeout=20, max_total_sec=35)
        txt = raw.decode("utf-8", errors="ignore")
        pat = rf"(https://\S+tess\d+-s\d+-(\d+)-\d+-[a-z]_{kind}\.fits)"
        return {int(tic_str): furl for furl, tic_str in re.findall(pat, txt)}
    except Exception as e:
        print(f"    Warning: sector {sector} {kind} index failed ({e})", flush=True)
        return {}


def detrend_2pass(t, f, dur_d):
    f_norm = f / np.median(f)
    win = int(round(max(0.6, min(2.0, 8.0 * dur_d)) * 720)) | 1
    win = min(max(win, 101), (len(f_norm) // 3) | 1)
    if win >= 51:
        trend1 = savgol_filter(f_norm, window_length=win, polyorder=2)
        res1 = f_norm / trend1
        s1 = 1.4826 * np.median(np.abs(res1 - np.median(res1)))
        if s1 > 0:
            dip_mask = res1 < (1.0 - 3.0 * s1)
            if np.any(dip_mask) and np.sum(~dip_mask) > win:
                f_interp = np.interp(t, t[~dip_mask], f_norm[~dip_mask])
                trend = savgol_filter(f_interp, window_length=win, polyorder=2)
            else:
                trend = trend1
        else:
            trend = trend1
        return f_norm / trend
    return f_norm


def fold_and_measure_sector(t, pdc, sap, bkg, c1, c2, period_d, t0, dur_d, allow_shift=False):
    """Fold a single sector LC at (period_d, t0, dur_d) and measure transit metrics."""
    flux = detrend_2pass(t, pdc, dur_d)
    sap_flux = detrend_2pass(t, sap, dur_d)

    # Optional tiny epoch refinement (+/- 0.002*P or +/- 0.03 d) for multi-year sectors
    best_t0 = t0
    if allow_shift:
        shifts = np.linspace(-min(0.03, 0.004 * period_d), min(0.03, 0.004 * period_d), 25)
        best_d = -1.0
        for sh in shifts:
            ph = ((t - (t0 + sh) + 0.5 * period_d) % period_d) - 0.5 * period_d
            in_m = np.abs(ph) <= 0.45 * dur_d
            if np.sum(in_m) >= 10:
                d_val = float(1.0 - np.mean(flux[in_m]))
                if d_val > best_d:
                    best_d = d_val
                    best_t0 = t0 + sh

    phase = ((t - best_t0 + 0.5 * period_d) % period_d) - 0.5 * period_d
    cycle = np.round((t - best_t0) / period_d).astype(int)
    in_tr = np.abs(phase) <= 0.45 * dur_d
    oot_tr = (np.abs(phase) > 1.3 * dur_d) & (np.abs(phase) <= max(0.35 * period_d, 4.0 * dur_d))
    if np.sum(oot_tr) < 100:
        oot_tr = np.abs(phase) > 1.3 * dur_d
    if np.sum(in_tr) < 15 or np.sum(oot_tr) < 100:
        return None

    oot_med = float(np.median(flux[oot_tr]))
    oot_sig = 1.4826 * float(np.median(np.abs(flux[oot_tr] - oot_med)))
    if oot_sig <= 0:
        return None
    depth = float(oot_med - np.mean(flux[in_tr]))
    snr = depth / (oot_sig / np.sqrt(np.sum(in_tr)))

    # U-shape
    in_c = np.abs(phase) <= 0.15 * dur_d
    d_c = float(oot_med - np.mean(flux[in_c])) if np.sum(in_c) >= 6 else depth
    v_ratio = d_c / depth if depth > 0 else 9.9

    # Odd vs Even
    odd_m = in_tr & (cycle % 2 != 0)
    even_m = in_tr & (cycle % 2 == 0)
    if np.sum(odd_m) >= 8 and np.sum(even_m) >= 8:
        d_odd = float(oot_med - np.mean(flux[odd_m]))
        d_even = float(oot_med - np.mean(flux[even_m]))
        err_oe = oot_sig * np.hypot(1.0 / np.sqrt(np.sum(odd_m)), 1.0 / np.sqrt(np.sum(even_m)))
        odd_even_sig = abs(d_odd - d_even) / err_oe if err_oe > 0 else np.nan
    else:
        odd_even_sig = np.nan

    # Phase 0.5 secondary
    ph_sec = ((t - (best_t0 + 0.5 * period_d) + 0.5 * period_d) % period_d) - 0.5 * period_d
    in_sec = np.abs(ph_sec) <= 0.45 * dur_d
    if np.sum(in_sec) >= 12:
        d_sec = float(oot_med - np.mean(flux[in_sec]))
        sec_snr = d_sec / (oot_sig / np.sqrt(np.sum(in_sec)))
    else:
        d_sec, sec_snr = np.nan, np.nan

    # Whole-orbit secondary search (eccentric EBs put the second eclipse away from phase 0.5)
    sec_scan = eb_guards.scan_secondary_eclipse(t, flux, period_d, best_t0, dur_d, depth)

    # SAP confirmation
    sap_med = float(np.median(sap_flux[oot_tr]))
    sap_sig = 1.4826 * float(np.median(np.abs(sap_flux[oot_tr] - sap_med)))
    sap_depth = float(sap_med - np.mean(sap_flux[in_tr]))
    sap_snr = sap_depth / (sap_sig / np.sqrt(np.sum(in_tr))) if sap_sig > 0 else 0.0
    sap_ratio = sap_depth / depth if depth > 0 else 0.0

    # SAP_BKG check
    vb = np.isfinite(bkg)
    if np.sum(in_tr & vb) >= 10 and np.sum(oot_tr & vb) >= 50:
        b_med = float(np.median(bkg[oot_tr & vb]))
        b_sig = 1.4826 * float(np.median(np.abs(bkg[oot_tr & vb] - b_med)))
        bkg_shift = float(np.median(bkg[in_tr & vb]) - b_med)
        bkg_sig = bkg_shift / (b_sig / np.sqrt(np.sum(in_tr & vb))) if b_sig > 0 else 0.0
    else:
        bkg_shift, bkg_sig = np.nan, np.nan

    # Centroids
    vc = np.isfinite(c1) & np.isfinite(c2)
    if np.sum(in_tr & vc) >= 10 and np.sum(oot_tr & vc) >= 50:
        dc1 = float(np.median(c1[in_tr & vc]) - np.median(c1[oot_tr & vc]))
        dc2 = float(np.median(c2[in_tr & vc]) - np.median(c2[oot_tr & vc]))
        s1 = 1.4826 * float(np.median(np.abs(c1[oot_tr & vc] - np.median(c1[oot_tr & vc])))) / np.sqrt(np.sum(in_tr & vc))
        s2 = 1.4826 * float(np.median(np.abs(c2[oot_tr & vc] - np.median(c2[oot_tr & vc])))) / np.sqrt(np.sum(in_tr & vc))
        mom_dr_px = float(np.hypot(dc1, dc2))
        mom_dr_sig = float(np.hypot(dc1 / s1, dc2 / s2)) if (s1 > 0 and s2 > 0) else np.nan
    else:
        mom_dr_px, mom_dr_sig = np.nan, np.nan

    return {
        "t0_used": best_t0,
        "n_in": int(np.sum(in_tr)),
        "n_transits": int(len(np.unique(cycle[in_tr]))),
        "depth_ppm": depth * 1e6,
        "snr": snr,
        "oot_sig_ppm": oot_sig * 1e6,
        "v_ratio": v_ratio,
        "odd_even_sig": odd_even_sig,
        "sec_depth_ppm": d_sec * 1e6 if np.isfinite(d_sec) else np.nan,
        "sec_snr": sec_snr,
        "sec_any_reason": eb_guards.secondary_reject_reason(sec_scan),
        "sec_any_phase": sec_scan.phase,
        "sec_any_snr": sec_scan.snr,
        "sap_depth_ppm": sap_depth * 1e6,
        "sap_snr": sap_snr,
        "sap_pdc_ratio": sap_ratio,
        "bkg_shift": bkg_shift,
        "bkg_sig": bkg_sig,
        "mom_dr_px": mom_dr_px,
        "mom_dr_sig": mom_dr_sig,
        "_data": (t, flux, sap_flux, bkg, c1, c2),
    }


def download_spoc_lc_arrays(sess, furl):
    raw = safe_get_bytes(sess, furl, connect_timeout=10, read_timeout=20, max_total_sec=30)
    with fits.open(BytesIO(raw)) as hdul:
        hdr = hdul[0].header
        hdr1 = hdul[1].header
        data = hdul[1].data
        cols = data.columns.names
        t = np.array(data["TIME"], dtype=float)
        pdc = np.array(data["PDCSAP_FLUX"], dtype=float)
        sap = np.array(data["SAP_FLUX"], dtype=float) if "SAP_FLUX" in cols else np.full_like(t, np.nan)
        bkg = np.array(data["SAP_BKG"], dtype=float) if "SAP_BKG" in cols else np.full_like(t, np.nan)
        q = np.array(data["QUALITY"], dtype=int)
        c1 = np.array(data["MOM_CENTR1"], dtype=float) if "MOM_CENTR1" in cols else np.full_like(t, np.nan)
        c2 = np.array(data["MOM_CENTR2"], dtype=float) if "MOM_CENTR2" in cols else np.full_like(t, np.nan)
        meta = {
            "ra": _flt(hdr.get("RA_OBJ")),
            "dec": _flt(hdr.get("DEC_OBJ")),
            "tmag": _flt(hdr.get("TESSMAG")),
            "teff": _flt(hdr.get("TEFF")),
            "radius_rsun": _flt(hdr.get("RADIUS")),
            "crowdsap": _flt(hdr1.get("CROWDSAP")),
        }
    good = np.isfinite(t) & np.isfinite(pdc) & np.isfinite(sap) & (q == 0) & (pdc > 0) & (sap > 0)
    return t[good], pdc[good], sap[good], bkg[good], c1[good], c2[good], meta


def vet_discovery_lc(sess, row, furl):
    try:
        t, pdc, sap, bkg, c1, c2, meta = download_spoc_lc_arrays(sess, furl)
    except Exception:
        return None
    if len(t) < 2500:
        return None
    if not (np.isfinite(meta["crowdsap"]) and meta["crowdsap"] > 0.80):
        return None
    if np.isfinite(meta["radius_rsun"]) and meta["radius_rsun"] >= 1.45:
        return None
    if np.isfinite(meta["teff"]) and meta["teff"] >= 6800.0:
        return None

    m = fold_and_measure_sector(
        t, pdc, sap, bkg, c1, c2,
        float(row["tce_period"]), float(row["tce_time0bt"]), float(row["tce_duration_hr"]) / 24.0,
        allow_shift=False,
    )
    if m is None:
        return None
    if m["n_transits"] < 2 or m["snr"] < 8.0:
        return None
    if not (200.0 <= m["depth_ppm"] <= 25000.0):
        return None
    if m["v_ratio"] > 1.50:
        return None
    if np.isfinite(m["odd_even_sig"]) and m["odd_even_sig"] > 3.0:
        return None
    if np.isfinite(m["sec_snr"]) and m["sec_snr"] > 3.5 and np.isfinite(m["sec_depth_ppm"]) and m["sec_depth_ppm"] > 0.25 * m["depth_ppm"]:
        return None
    if m["sec_any_reason"]:
        return None
    if not np.isfinite(m["bkg_sig"]) or abs(m["bkg_sig"]) >= 3.0:
        return None
    if m["sap_snr"] < 4.0 or not (0.45 <= m["sap_pdc_ratio"] <= 1.85):
        return None
    if not np.isfinite(m["mom_dr_sig"]) or m["mom_dr_sig"] >= 4.0:
        return None

    rstar = meta["radius_rsun"] if np.isfinite(meta["radius_rsun"]) else float(row["tce_sradius"])
    rp_rearth = float(rstar * np.sqrt(m["depth_ppm"] * 1e-6) * 109.076) if np.isfinite(rstar) else float(row["tce_prad"])
    if np.isfinite(rp_rearth) and rp_rearth >= 14.0:
        return None

    out = {
        "tic": int(row["tic"]),
        "sector": int(row["sector"]),
        "n_tce_sectors_s60_99": int(row["n_tce_sectors_s60_99"]),
        "ra": meta["ra"] if np.isfinite(meta["ra"]) else float(row["tce_ra"]),
        "dec": meta["dec"] if np.isfinite(meta["dec"]) else float(row["tce_dec"]),
        "tmag": meta["tmag"] if np.isfinite(meta["tmag"]) else float(row["tce_tmag"]),
        "teff": meta["teff"] if np.isfinite(meta["teff"]) else float(row["tce_steff"]),
        "radius_rsun": rstar,
        "crowdsap": meta["crowdsap"],
        "period_d": float(row["tce_period"]),
        "epoch_btjd": float(row["tce_time0bt"]),
        "duration_hr": float(row["tce_duration_hr"]),
        "tce_model_snr": float(row["tce_model_snr"]),
        "rp_rearth": rp_rearth,
        "s1_depth_ppm": m["depth_ppm"],
        "s1_snr": m["snr"],
        "s1_n_transits": m["n_transits"],
        "s1_v_ratio": m["v_ratio"],
        "s1_odd_even_sig": m["odd_even_sig"],
        "s1_sec_snr": m["sec_snr"],
        "s1_sap_snr": m["sap_snr"],
        "s1_sap_pdc_ratio": m["sap_pdc_ratio"],
        "s1_bkg_sig": m["bkg_sig"],
        "s1_mom_dr_px": m["mom_dr_px"],
        "s1_mom_dr_sig": m["mom_dr_sig"],
        "furl": furl,
        "exofop_url": f"https://exofop.ipac.caltech.edu/tess/target.php?id={int(row['tic'])}",
        "_s1_data": m["_data"],
    }
    return out


def query_gaia_single_star(sess, ra, dec, radius_arcsec=42.0):
    """Query ESA Gaia DR3 (with VizieR fallback) including RUWE AND non_single_star!"""
    adql_esa = (
        f"SELECT source_id, ra, dec, phot_g_mean_mag, ruwe, non_single_star, "
        f"DISTANCE(POINT('ICRS', ra, dec), POINT('ICRS', {ra:.6f}, {dec:.6f}))*3600.0 AS sep_arcsec "
        f"FROM gaiadr3.gaia_source "
        f"WHERE 1=CONTAINS(POINT('ICRS', ra, dec), CIRCLE('ICRS', {ra:.6f}, {dec:.6f}, {radius_arcsec/3600.0:.6f})) "
        f"ORDER BY sep_arcsec ASC"
    )
    df = None
    try:
        r = sess.post(GAIA_ESA_TAP, data={"REQUEST": "doQuery", "LANG": "ADQL", "FORMAT": "csv", "QUERY": adql_esa}, timeout=(10, 20))
        r.raise_for_status()
        df = pd.read_csv(StringIO(r.text))
    except Exception:
        adql_viz = (
            f'SELECT Source AS source_id, RA_ICRS AS ra, DE_ICRS AS dec, Gmag AS phot_g_mean_mag, RUWE AS ruwe, NSS AS non_single_star, '
            f"DISTANCE(POINT('ICRS', RA_ICRS, DE_ICRS), POINT('ICRS', {ra:.6f}, {dec:.6f}))*3600.0 AS sep_arcsec "
            f'FROM "I/355/gaiadr3" '
            f"WHERE 1=CONTAINS(POINT('ICRS', RA_ICRS, DE_ICRS), CIRCLE('ICRS', {ra:.6f}, {dec:.6f}, {radius_arcsec/3600.0:.6f})) "
            f"ORDER BY sep_arcsec ASC"
        )
        try:
            r = sess.post(VIZIER_TAP, data={"REQUEST": "doQuery", "LANG": "ADQL", "FORMAT": "csv", "QUERY": adql_viz}, timeout=(10, 20))
            r.raise_for_status()
            df = pd.read_csv(StringIO(r.text))
        except Exception as e:
            return np.nan, -1, np.nan, -1, f"ERR:{str(e)[:20]}", pd.DataFrame()

    if df is None or df.empty:
        return np.nan, -1, np.nan, 0, "NONE", pd.DataFrame()
    prim = df.iloc[0]
    ruwe = _flt(prim.get("ruwe"))
    nss_raw = _flt(prim.get("non_single_star"))
    nss = int(nss_raw) if np.isfinite(nss_raw) else 0
    g_prim = _flt(prim.get("phot_g_mean_mag"))
    nb = df.iloc[1:].copy()
    if nb.empty:
        return ruwe, nss, g_prim, 0, "NONE", df
    nb["dG"] = nb["phot_g_mean_mag"] - g_prim
    bright = nb[nb["dG"] < 4.0]
    nb_str = f"sep={bright.sort_values('dG').iloc[0]['sep_arcsec']:.1f}\", dG={bright.sort_values('dG').iloc[0]['dG']:+.2f}" if len(bright) > 0 else "NONE<4mag"
    return ruwe, nss, g_prim, len(bright), nb_str, df


def query_simbad(sess, ra, dec, radius_arcsec=15.0):
    adql = (
        f"SELECT main_id, otype, "
        f"DISTANCE(POINT('ICRS', ra, dec), POINT('ICRS', {ra:.6f}, {dec:.6f}))*3600.0 AS sep_arcsec "
        f"FROM basic WHERE CONTAINS(POINT('ICRS', ra, dec), CIRCLE('ICRS', {ra:.6f}, {dec:.6f}, {radius_arcsec/3600.0:.6f})) = 1 "
        f"ORDER BY sep_arcsec ASC"
    )
    try:
        r = sess.post(SIMBAD_TAP, data={"REQUEST": "doQuery", "LANG": "ADQL", "FORMAT": "csv", "QUERY": adql}, timeout=(10, 20))
        r.raise_for_status()
        df = pd.read_csv(StringIO(r.text))
        if df.empty:
            return "NOT_IN_SIMBAD", ""
        row = df.iloc[0]
        return f"{row['main_id']} ({row['otype']}, {row['sep_arcsec']:.1f}\")", str(row["otype"])
    except Exception as e:
        return f"ERR:{str(e)[:20]}", ""


def query_nea_confirmed(sess, ra, dec, radius_arcsec=20.0):
    adql = (
        f"SELECT pl_name FROM pscomppars "
        f"WHERE 1=CONTAINS(POINT('ICRS', ra, dec), CIRCLE('ICRS', {ra:.6f}, {dec:.6f}, {radius_arcsec/3600.0:.6f}))"
    )
    try:
        r = sess.post(NEA_TAP, data={"query": adql, "format": "csv"}, timeout=(10, 20))
        r.raise_for_status()
        df = pd.read_csv(StringIO(r.text))
        if df.empty:
            return "NONE"
        return ",".join(df["pl_name"].astype(str).tolist()[:3])
    except Exception:
        return "ERR"


def query_exofop_status(sess, tic):
    try:
        r = sess.get(f"https://exofop.ipac.caltech.edu/tess/target.php?id={tic}", timeout=(10, 20))
        if r.status_code != 200:
            return f"HTTP_{r.status_code}"
        txt = r.text
        has_toi = "TOI-" in txt or bool(re.search(r"TOI\s*\(\s*[1-9]", txt))
        has_ctoi = bool(re.search(r"CTOI\s*\(\s*[1-9]", txt))
        has_tce = bool(re.search(r"TCE\s*\(\s*[1-9]", txt))
        return f"TOI={int(has_toi)},cTOI={int(has_ctoi)},TCE={int(has_tce)}"
    except Exception as e:
        return f"ERR:{str(e)[:20]}"


def find_other_spoc_sectors_mast(sess, tic, exclude_sector):
    """Query MAST CAOM API directly for all other 2-min SPOC LC FITS URLs for this TIC."""
    req = {
        "service": "Mast.Caom.Filtered",
        "format": "json",
        "params": {
            "columns": "obs_id,dataURL,t_exptime",
            "filters": [
                {"paramName": "obs_collection", "values": ["TESS"]},
                {"paramName": "dataproduct_type", "values": ["timeseries"]},
                {"paramName": "target_name", "values": [str(tic)]},
            ],
        },
    }
    try:
        r = sess.post(MAST_INVOKE_URL, data={"request": json.dumps(req)}, timeout=(10, 20))
        r.raise_for_status()
        rows = r.json().get("data", [])
    except Exception:
        return []

    other = []
    seen_s = {exclude_sector}
    for row in rows:
        obs_id = str(row.get("obs_id", ""))
        durl = str(row.get("dataURL", ""))
        expt = _flt(row.get("t_exptime"))
        if not durl.endswith("_lc.fits"):
            continue
        if np.isfinite(expt) and abs(expt - 120.0) > 20.0:
            continue
        m = re.search(r"-s(\d{4})-", obs_id)
        if not m:
            continue
        sec = int(m.group(1))
        if sec in seen_s:
            continue
        seen_s.add(sec)
        full_url = f"https://mast.stsci.edu/api/v0.1/Download/file/?uri={durl}" if durl.startswith("mast:") else durl
        other.append((sec, full_url))
    other.sort(key=lambda x: x[0], reverse=True)
    return other[:4]  # check up to 4 newest other SPOC sectors


def run_tpf_diff_image(sess, tp_url, cand, gaia_df, out_plot_path):
    if not tp_url:
        return np.nan, np.nan, "NO_TPF_URL"
    try:
        raw = safe_get_bytes(sess, tp_url, connect_timeout=10, read_timeout=25, max_total_sec=40)
        with fits.open(BytesIO(raw)) as hdul:
            data = hdul[1].data
            t = np.array(data["TIME"], dtype=float)
            flux_cube = np.array(data["FLUX"], dtype=float)
            q = np.array(data["QUALITY"], dtype=int)
            aperture = np.array(hdul[2].data, dtype=int)
            wcs = WCS(hdul[2].header)
    except Exception as e:
        return np.nan, np.nan, f"TPF_ERR:{str(e)[:20]}"

    valid = np.isfinite(t) & (q == 0)
    t, flux_cube = t[valid], flux_cube[valid]
    p_d, t0, dur_d = cand["period_d"], cand["epoch_btjd"], cand["duration_hr"] / 24.0
    phase = ((t - t0 + 0.5 * p_d) % p_d) - 0.5 * p_d
    in_tr = np.abs(phase) <= 0.45 * dur_d
    oot = (np.abs(phase) > 1.3 * dur_d) & (np.abs(phase) <= max(0.3 * p_d, 3.5 * dur_d))
    if np.sum(in_tr) < 10 or np.sum(oot) < 30:
        return np.nan, np.nan, "TOO_FEW_FRAMES"

    oot_img = np.nanmedian(flux_cube[oot], axis=0)
    in_img = np.nanmedian(flux_cube[in_tr], axis=0)
    diff_img = oot_img - in_img

    ra_tgt, dec_tgt = cand["ra"], cand["dec"]
    tgt_col, tgt_row = wcs.all_world2pix([[ra_tgt, dec_tgt]], 0)[0]
    transit_id = np.round((t - t0) / p_d).astype(int)
    cres = eb_guards.centroid_with_uncertainty(flux_cube, in_tr, oot, transit_id, float(tgt_row), float(tgt_col))
    cent_r, cent_c, offset_px = cres.cent_row, cres.cent_col, cres.offset_px
    ra_diff, dec_diff = wcs.all_pix2world([[cent_c, cent_r]], 0)[0]
    offset_as = float(np.hypot((ra_diff - ra_tgt) * np.cos(np.radians(dec_tgt)), dec_diff - dec_tgt) * 3600.0)
    host_flag, host_detail = eb_guards.localize_host(
        float(ra_diff), float(dec_diff), ra_tgt, dec_tgt, _flt(cand.get("gaia_gmag")),
        gaia_df, _flt(cand.get("depth_ppm", cand.get("s1_depth_ppm"))),
    )
    flag = eb_guards.tpf_verdict(cres, host_flag)
    cand["tpf_offset_sigma"] = cres.offset_sigma
    cand["tpf_host_flag"] = host_flag
    cand["tpf_host_detail"] = host_detail

    fig, axes = plt.subplots(1, 2, figsize=(11.5, 5.2))
    fig.suptitle(
        f"TIC {cand['tic']} (S{cand['sector']}, P={p_d:.5f}d) TPF Difference-Image | Offset = {offset_px:.2f} px ({offset_as:.1f}\") => {flag}",
        fontsize=10.5, fontweight="bold", color="darkgreen" if flag == "ON-TARGET" else "crimson",
    )
    ap_mask = (aperture & 2) > 0
    for ax, img, title, cmap in [
        (axes[0], oot_img, "Out-of-Transit Mean Image (e-/s)", "viridis"),
        (axes[1], diff_img, "Out - In Transit Difference Image (e-/s)", "inferno"),
    ]:
        im = ax.imshow(img, origin="lower", cmap=cmap, aspect="equal")
        plt.colorbar(im, ax=ax, fraction=0.046, pad=0.04)
        for r_i in range(ap_mask.shape[0]):
            for c_i in range(ap_mask.shape[1]):
                if ap_mask[r_i, c_i]:
                    ax.add_patch(plt.Rectangle((c_i - 0.5, r_i - 0.5), 1, 1, fill=False, ec="cyan", lw=1.1, alpha=0.8))
        if gaia_df is not None and not gaia_df.empty:
            g_sub = gaia_df[gaia_df["phot_g_mean_mag"] < 17.0]
            if not g_sub.empty:
                g_pix = wcs.all_world2pix(np.column_stack([g_sub["ra"], g_sub["dec"]]), 0)
                ax.scatter(g_pix[:, 0], g_pix[:, 1], s=25, facecolors="none", edgecolors="white", lw=1.0, label="Gaia G<17")
        ax.scatter([tgt_col], [tgt_row], marker="*", s=160, c="lime", edgecolors="black", lw=0.8, label="Target TIC")
        ax.scatter([cent_c], [cent_r], marker="x", s=110, c="red", lw=2.0, label=f"Diff Peak ({offset_px:.2f} px)")
        ax.set_title(title, fontsize=9.5)
        ax.legend(fontsize=7.5, loc="upper right")
    plt.tight_layout(rect=[0, 0, 1, 0.93])
    plt.savefig(out_plot_path, dpi=150)
    plt.close(fig)
    return offset_px, offset_as, flag


def make_multisector_4panel_plot(cand, s2_data, out_path):
    t1, pdc1, sap1, bkg1, c1_1, c2_1 = cand["_s1_data"]
    p_d, t0, dur_hr = cand["period_d"], cand["epoch_btjd"], cand["duration_hr"]
    win_hr = min(0.45 * p_d * 24.0, max(5.0, 3.5 * dur_hr))
    step_hr = max(0.15, dur_hr / 10.0)
    bins = np.arange(-win_hr, win_hr + step_hr, step_hr)

    def _bin(x, y):
        bx, by = [], []
        for b0, b1 in zip(bins[:-1], bins[1:]):
            m = (x >= b0) & (x < b1)
            if np.sum(m) >= 3:
                bx.append(0.5 * (b0 + b1))
                by.append(np.median(y[m]))
        return bx, by

    fig, axes = plt.subplots(2, 2, figsize=(13.5, 8.8))
    fig.suptitle(
        f"TIC {cand['tic']} [S{cand['sector']} + S{cand['s2_sector']} CONFIRMED | P={p_d:.5f}d, Rp~{cand['rp_rearth']:.2f}Re] | "
        f"Tmag={cand['tmag']:.2f}, Teff={cand['teff']:.0f}K, R*={cand['radius_rsun']:.2f}Rs\n"
        f"Gaia RUWE={cand['gaia_ruwe']:.2f}, NSS={cand['gaia_nss']} | TPF={cand['tpf_flag']} ({cand['tpf_offset_px']:.2f}px) | "
        f"SIMBAD={cand['simbad']} | ExoFOP={cand['exofop_status']}",
        fontsize=9.0, fontweight="bold",
    )

    # Panel 1: Discovery Sector folded PDCSAP vs SAP
    x1 = (((t1 - t0 + 0.5 * p_d) % p_d) - 0.5 * p_d) * 24.0
    zm1 = np.abs(x1) <= win_hr
    ax = axes[0, 0]
    ax.scatter(x1[zm1], pdc1[zm1], s=3, c="steelblue", alpha=0.25)
    bx, by = _bin(x1[zm1], pdc1[zm1])
    ax.plot(bx, by, c="crimson", lw=2.0, label="PDCSAP binned")
    bxs, bys = _bin(x1[zm1], sap1[zm1])
    ax.plot(bxs, bys, c="darkorange", lw=1.6, ls="--", label="SAP binned")
    ax.axhline(1.0, color="gray", lw=0.8, ls=":")
    ax.axvspan(-0.5 * dur_hr, 0.5 * dur_hr, color="crimson", alpha=0.08)
    ax.set_title(f"Discovery S{cand['sector']}: {cand['s1_depth_ppm']:.0f}ppm (SNR={cand['s1_snr']:.1f}, SAP={cand['s1_sap_snr']:.1f}s, OE={cand['s1_odd_even_sig']:.1f}s)", fontsize=8.5)
    ax.set_xlabel("Hours from Mid-Transit")
    ax.set_ylabel("Norm. Flux")
    ax.legend(fontsize=7.5, loc="lower right")

    # Panel 2: Confirming 2nd Sector folded PDCSAP vs SAP
    ax = axes[0, 1]
    if s2_data is not None:
        t2, pdc2, sap2, _, _, _ = s2_data
        t0_2 = cand["s2_t0_used"]
        x2 = (((t2 - t0_2 + 0.5 * p_d) % p_d) - 0.5 * p_d) * 24.0
        zm2 = np.abs(x2) <= win_hr
        ax.scatter(x2[zm2], pdc2[zm2], s=3, c="seagreen", alpha=0.25)
        bx2, by2 = _bin(x2[zm2], pdc2[zm2])
        ax.plot(bx2, by2, c="darkgreen", lw=2.0, label=f"S{cand['s2_sector']} PDCSAP")
        bx2s, by2s = _bin(x2[zm2], sap2[zm2])
        ax.plot(bx2s, by2s, c="darkorange", lw=1.5, ls="--", label=f"S{cand['s2_sector']} SAP")
        ax.axhline(1.0, color="gray", lw=0.8, ls=":")
        ax.axvspan(-0.5 * dur_hr, 0.5 * dur_hr, color="darkgreen", alpha=0.08)
        ax.legend(fontsize=7.5, loc="lower right")
    ax.set_title(f"2nd Sector S{cand['s2_sector']} Confirmation: {cand['s2_depth_ppm']:.0f}ppm (SNR={cand['s2_snr']:.1f}, ratio={cand['s2_s1_depth_ratio']:.2f})", fontsize=8.5)
    ax.set_xlabel("Hours from Mid-Transit")
    ax.set_ylabel("Norm. Flux")

    # Panel 3: Discovery Sector SAP_BKG
    ax = axes[1, 0]
    ax.scatter(x1[zm1], bkg1[zm1], s=3, c="darkgreen", alpha=0.35)
    bxb, byb = _bin(x1[zm1], bkg1[zm1])
    ax.plot(bxb, byb, c="black", lw=1.5)
    ax.axvspan(-0.5 * dur_hr, 0.5 * dur_hr, color="crimson", alpha=0.10)
    ax.set_title(f"S{cand['sector']} SAP_BKG ({cand['s1_bkg_sig']:+.2f}s) | Sec@0.5={cand['s1_sec_snr']:.1f}s", fontsize=8.8)
    ax.set_xlabel("Hours from Mid-Transit")
    ax.set_ylabel("SAP_BKG (e-/s)")

    # Panel 4: Discovery Sector Centroids
    ax = axes[1, 1]
    ax.scatter(x1[zm1], c1_1[zm1] - np.nanmedian(c1_1[zm1]), s=3, c="teal", alpha=0.35, label="dX")
    ax.scatter(x1[zm1], c2_1[zm1] - np.nanmedian(c2_1[zm1]), s=3, c="purple", alpha=0.35, label="dY")
    ax.axvspan(-0.5 * dur_hr, 0.5 * dur_hr, color="crimson", alpha=0.10)
    ax.axhline(0.0, color="gray", lw=0.8, ls=":")
    ax.set_title(f"S{cand['sector']} Centroid Shift: dR={cand['s1_mom_dr_px']:.4f} px ({cand['s1_mom_dr_sig']:.2f}s)", fontsize=8.8)
    ax.set_xlabel("Hours from Mid-Transit")
    ax.set_ylabel("Centroid Residual (px)")
    ax.legend(fontsize=7.5, loc="upper right")

    plt.tight_layout(rect=[0, 0, 1, 0.92])
    plt.savefig(out_path, dpi=150)
    plt.close(fig)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--max-lc", type=int, default=300, help="Max top DV-clean S60-S99 TCEs to download & vet")
    parser.add_argument("--max-sectors", type=int, default=20, help="Max single-sector TCE CSVs in S60-S99")
    args = parser.parse_args()

    t0 = time.time()
    sess = make_session(pool_size=12)
    known_tics = fetch_known_exofop_tics(sess)

    shortlist_csv = os.path.join(OUT_DIR, "tce_shortlist_s60_s99.csv")
    df_short = None
    if os.path.exists(shortlist_csv) and os.path.getsize(shortlist_csv) > 200:
        df_short = pd.read_csv(shortlist_csv)
        if "shortlist_version" not in df_short.columns or not (df_short["shortlist_version"].astype(str) == SHORTLIST_VERSION).all():
            print("[2-3/6] Cached shortlist predates the EB sibling check; rebuilding.", flush=True)
            df_short = None
        else:
            print(f"[2-3/6] Loaded cached shortlist ({len(df_short)} TCEs) from {shortlist_csv}", flush=True)
    if df_short is None:
        sel_csvs = discover_s60_s99_tce_csvs(sess, min_sec=60, max_sec=99, max_sectors=args.max_sectors)
        df_short = load_and_filter_tce_tables(sess, sel_csvs, known_tics)
        df_short.to_csv(shortlist_csv, index=False)

    if df_short.empty:
        print("No DV-clean unpromoted TCEs found in S60–S99.")
        return

    df_work = df_short.head(args.max_lc).copy()
    sectors_needed = sorted(df_work["sector"].unique().tolist())
    print(f"[4/6] Fetching LC URL maps for {len(sectors_needed)} sectors & vetting top {len(df_work)} TCEs (max_workers={MAX_WORKERS})...", flush=True)
    lc_maps = {sec: fetch_sector_url_map(sess, sec, kind="lc") for sec in sectors_needed}

    tasks = []
    for _, row in df_work.iterrows():
        furl = lc_maps.get(int(row["sector"]), {}).get(int(row["tic"]))
        if furl:
            tasks.append((row, furl))

    lc_passed = []
    done = 0
    with ThreadPoolExecutor(max_workers=MAX_WORKERS) as ex:
        futs = [ex.submit(vet_discovery_lc, sess, row, furl) for row, furl in tasks]
        for fut in as_completed(futs):
            done += 1
            res = fut.result()
            if res is not None:
                lc_passed.append(res)
                print(
                    f"    [LC-PASS] TIC {res['tic']} (S{res['sector']}, P={res['period_d']:.5f}d, Rp={res['rp_rearth']:.2f}Re, "
                    f"SNR={res['s1_snr']:.1f}, SAP={res['s1_sap_snr']:.1f}s, OE={res['s1_odd_even_sig']:.1f}s, BKG={res['s1_bkg_sig']:+.1f}s, dR={res['s1_mom_dr_sig']:.1f}s)",
                    flush=True,
                )
            if done % 50 == 0:
                print(f"    ...vetted {done}/{len(tasks)} LCs ({time.time()-t0:.1f}s), {len(lc_passed)} LC-passed", flush=True)

    lc_passed.sort(key=lambda x: (x["n_tce_sectors_s60_99"], x["s1_snr"]), reverse=True)
    pd.DataFrame([{k: v for k, v in c.items() if k != "_s1_data"} for c in lc_passed]).to_csv(
        os.path.join(OUT_DIR, "lc_passed_s60_s99.csv"), index=False
    )
    print(f"[5/6] Discovery LC vetting complete: {len(lc_passed)} passed out of {len(tasks)} TCEs.", flush=True)

    vetted_csv = os.path.join(OUT_DIR, "vetted_s60_s99_planets.csv")
    rej_csv = os.path.join(OUT_DIR, "rejected_s60_s99.csv")
    vetted_rows = []
    rejected_rows = []
    tp_maps = {}

    print(f"[6/6] Running Gaia Single-Star Gate + SIMBAD/NEA/ExoFOP + >=2-Sector Confirmation + TPF < 0.50 px on {len(lc_passed)} LC-passed TCEs...", flush=True)
    for i, c in enumerate(lc_passed, 1):
        try:
            tic, sec = c["tic"], c["sector"]
            # Step A: Gaia DR3 Single-Star Gate BEFORE heavy downloads!
            ruwe, nss, gaia_g, n_bright, nb_str, gaia_df = query_gaia_single_star(sess, c["ra"], c["dec"])
            c["gaia_ruwe"] = ruwe
            c["gaia_nss"] = nss
            c["gaia_gmag"] = gaia_g
            c["gaia_bright_nb"] = n_bright
            c["gaia_worst_nb"] = nb_str

            gaia_ok = (np.isfinite(ruwe) and ruwe < 1.25) and (nss == 0)
            if not gaia_ok:
                row_r = {k: v for k, v in c.items() if k != "_s1_data"}
                row_r["reject_reason"] = f"GAIA_BINARY(RUWE={ruwe:.2f},NSS={nss})"
                rejected_rows.append(row_r)
                print(f"    [{i}/{len(lc_passed)}] TIC {tic}: REJECT {row_r['reject_reason']}", flush=True)
                pd.DataFrame(rejected_rows).to_csv(rej_csv, index=False)
                continue

            # Step B: SIMBAD + NASA Exoplanet Archive + ExoFOP novelty check
            simbad_str, otype = query_simbad(sess, c["ra"], c["dec"])
            nea_str = query_nea_confirmed(sess, c["ra"], c["dec"])
            exofop_str = query_exofop_status(sess, tic)
            c["simbad"] = simbad_str
            c["simbad_otype"] = otype
            c["nea_confirmed"] = nea_str
            c["exofop_status"] = exofop_str

            simbad_clean = not (any(bo.lower() == otype.lower() for bo in BAD_SIMBAD_OTYPES) or ("EB" in otype))
            # Fail closed: a check that errored is UNVERIFIED, never "clean".
            nea_clean = nea_str == "NONE"
            exofop_clean = ("TOI=0,cTOI=0" in exofop_str) and ("ERR" not in exofop_str) and ("HTTP_" not in exofop_str)
            if not (simbad_clean and nea_clean and exofop_clean):
                row_r = {k: v for k, v in c.items() if k != "_s1_data"}
                row_r["reject_reason"] = f"KNOWN(SIMBAD={otype},NEA={nea_str},ExoFOP={exofop_str})"
                rejected_rows.append(row_r)
                print(f"    [{i}/{len(lc_passed)}] TIC {tic}: REJECT {row_r['reject_reason']}", flush=True)
                pd.DataFrame(rejected_rows).to_csv(rej_csv, index=False)
                continue

            # Step C: Mandatory >=2-Sector TESS SPOC Confirmation!
            other_secs = find_other_spoc_sectors_mast(sess, tic, exclude_sector=sec)
            best_s2 = None
            best_s2_data = None
            confirming_sectors = [sec]
            for s2, s2_url in other_secs:
                try:
                    t2, pdc2, sap2, bkg2, c1_2, c2_2, _ = download_spoc_lc_arrays(sess, s2_url)
                    if len(t2) < 2000:
                        continue
                    m2 = fold_and_measure_sector(
                        t2, pdc2, sap2, bkg2, c1_2, c2_2,
                        c["period_d"], c["epoch_btjd"], c["duration_hr"] / 24.0,
                        allow_shift=True,
                    )
                    if m2 is None:
                        continue
                    ratio = m2["depth_ppm"] / c["s1_depth_ppm"] if c["s1_depth_ppm"] > 0 else 0.0
                    if m2["snr"] >= 4.0 and (0.40 <= ratio <= 2.20):
                        confirming_sectors.append(s2)
                        if best_s2 is None or m2["snr"] > best_s2["snr"]:
                            best_s2 = dict(m2)
                            best_s2["sector"] = s2
                            best_s2["ratio"] = ratio
                            best_s2_data = m2["_data"]
                except Exception:
                    continue

            c["n_confirmed_sectors"] = len(confirming_sectors)
            c["confirmed_sectors"] = ",".join(str(s) for s in sorted(confirming_sectors))
            if best_s2 is None:
                row_r = {k: v for k, v in c.items() if k != "_s1_data"}
                row_r["reject_reason"] = f"NO_2ND_SECTOR_CONFIRM(checked={len(other_secs)}_other_sectors)"
                rejected_rows.append(row_r)
                print(f"    [{i}/{len(lc_passed)}] TIC {tic}: REJECT {row_r['reject_reason']}", flush=True)
                pd.DataFrame(rejected_rows).to_csv(rej_csv, index=False)
                continue

            c["s2_sector"] = best_s2["sector"]
            c["s2_t0_used"] = best_s2["t0_used"]
            c["s2_depth_ppm"] = best_s2["depth_ppm"]
            c["s2_snr"] = best_s2["snr"]
            c["s2_s1_depth_ratio"] = best_s2["ratio"]

            # Step D: Inline TPF Out-minus-In Difference-Image Centroid < 0.50 px
            if sec not in tp_maps:
                tp_maps[sec] = fetch_sector_url_map(sess, sec, kind="tp")
            tp_url = tp_maps[sec].get(tic, "")
            tpf_plot = os.path.join(PLOT_DIR, f"tic_{tic}_s{sec}_tpf.png")
            off_px, off_as, tpf_flag = run_tpf_diff_image(sess, tp_url, c, gaia_df, tpf_plot)
            c["tpf_offset_px"] = off_px
            c["tpf_offset_arcsec"] = off_as
            c["tpf_flag"] = tpf_flag
            c["tpf_plot_path"] = tpf_plot if os.path.exists(tpf_plot) else ""

            lc_plot = os.path.join(PLOT_DIR, f"tic_{tic}_s{sec}_4panel.png")
            make_multisector_4panel_plot(c, best_s2_data, lc_plot)
            c["lc_plot_path"] = lc_plot

            row_out = {k: v for k, v in c.items() if k != "_s1_data"}
            if tpf_flag == "ON-TARGET":
                vetted_rows.append(row_out)
                pd.DataFrame(vetted_rows).to_csv(vetted_csv, index=False)
                print(
                    f"    >>> [{i}/{len(lc_passed)}] [GOLD PASS] TIC {tic} (S{sec}+S{c['s2_sector']}, P={c['period_d']:.5f}d, Rp={c['rp_rearth']:.2f}Re) | "
                    f"S1={c['s1_snr']:.1f}s, S2={c['s2_snr']:.1f}s | RUWE={ruwe:.2f}, NSS=0 | TPF={off_px:.2f}px ON-TARGET | SIMBAD={simbad_str}",
                    flush=True,
                )
            else:
                row_out["reject_reason"] = f"TPF={tpf_flag}({off_px:.2f}px)"
                rejected_rows.append(row_out)
                pd.DataFrame(rejected_rows).to_csv(rej_csv, index=False)
                print(f"    [{i}/{len(lc_passed)}] TIC {tic}: REJECT {row_out['reject_reason']}", flush=True)
        except Exception as e:
            print(f"    [{i}/{len(lc_passed)}] TIC {c['tic']}: ERROR ({e})", flush=True)
            continue

    if not os.path.exists(vetted_csv):
        pd.DataFrame(vetted_rows).to_csv(vetted_csv, index=False)
    print(
        f"\n[DONE] Wave-3 Angle B (S60–S99 2-Sector Confirmed TCE Rescue) finished in {time.time()-t0:.1f}s! "
        f"{len(vetted_rows)} GOLD 2-sector-confirmed ON-TARGET candidates saved to {vetted_csv} ({len(rejected_rows)} rejected).",
        flush=True,
    )


if __name__ == "__main__":
    main()
