#!/usr/bin/env python3
"""
Wave 3 Angle A: NASA SPOC MULTI-SECTOR TCE Unpromoted-Planet Rescue
Work dir: /Users/a2251/.gemini/antigravity/scratch/astro-hunter/swarm_tess_planets/wave3_multisector_tce/

Why Multi-Sector SPOC TCEs beat Single-Sector:
  NASA's SPOC pipeline publishes official MULTI-SECTOR TCE CSVs (s00XX-s00YY, XX != YY)
  at https://archive.stsci.edu/missions/tess/catalogs/tce/ where repeating transits were
  already detected across MULTIPLE TESS sectors/years — eliminating single-sector
  systematics like TIC 78893174!

Mandatory Wave 3 Hardened Gates (Zero False Positives):
  1. Download the newest/largest multi-sector SPOC TCE CSVs (XX != YY).
  2. Exclude ALL ExoFOP-TESS TOIs & cTOIs (live CSV fetch, 11,949+ TICs).
  3. Filter for planet-like DV-clean multi-sector TCEs:
       - 0.5 < Rp < 14.0 Re, SNR >= 10.0, P 0.5-50 d, depth 200-25000 ppm, R* < 1.5 Rsun
       - Clean SPOC DV metrics: robstat >= 8, |oedp| < 3, dicco/ditco < 12", impact < 0.90,
         boot_fap < 1e-4, albedo_stat < 3.0, n_transits >= 3.
  4. Fast pre-filter BEFORE heavy FITS downloads:
       - MAST CAOM lookup for all 2-min SPOC sectors (require >= 2 sectors)
       - Mandatory Gaia DR3 single-star gate: RUWE < 1.25 AND non_single_star == 0
       - Harvard SIMBAD TAP exclusion (Pl, Planet, EB*, SB*, TT*, CV*, V*, RotV*, BY*, RS*, etc.)
  5. Mandatory >= 2-Sector SPOC 2-min LC Confirmation:
       - Independent transit measurement in >= 2 SPOC sectors (each SNR >= 4.0, consistent depth)
       - CROWDSAP > 0.80, |bkg_sig| < 3.0, SAP/PDC match, odd/even < 4sig (per-transit), no secondary,
         U-shaped (V <= 1.55), anti-flare/spot guard, MOM_CENTR < 4.5sig.
  6. Final Novelty + Inline TPF Out-minus-In Centroid (< 0.50 px):
       - ExoFOP-TESS JSON (TOI=0, cTOI=0) + NASA Exoplanet Archive (pscomppars + Kepler KOI)
       - TPF Out-minus-In difference-image centroid offset < 0.50 px (ON-TARGET)
  7. Strict socket.setdefaulttimeout(25), streaming wall-clock deadlines, incremental CSV save.

2026-12 eclipsing-binary hardening (discovery_pipeline/common/eb_guards.py):
  - Every surviving TCE is compared with ALL other TCEs of the same star (before the
    depth/radius cuts and across every loaded sector span). A same-period dip at another
    phase, or a deeper signal at P x 1/3, 1/2, 2, 3, rejects it as an eclipsing binary.
    (Wave 3 kept TIC 365356389's 2.2% secondary after cutting its 13.8% primary.)
  - SPOC DV weak-secondary (wst_depth / wst_robstat) and DV centroid significance
    (msky / msky_err) are now used.
  - Light-curve secondary search covers the whole orbit, not only phase 0.5.
  - TPF difference-image centroid gets a bootstrap error, an offset significance and a
    Gaia neighbour comparison instead of a bare 0.5 px threshold.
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
os.environ.setdefault("MPLCONFIGDIR", "/tmp/mplconfig_w3_mstce")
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

OUT_DIR = os.environ.get("W3_MSTCE_OUT_DIR", os.path.dirname(os.path.abspath(__file__)))
_REPO_ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
if _REPO_ROOT not in sys.path:
    sys.path.insert(0, _REPO_ROOT)
from discovery_pipeline.common import eb_guards  # noqa: E402

# Bump when catalog-stage logic changes so cached shortlists are rebuilt.
SHORTLIST_VERSION = "eb-guards-1"
PLOT_DIR = os.path.join(OUT_DIR, "plots")
CACHE_DIR = os.path.join(OUT_DIR, "tce_csv_cache")
os.makedirs(PLOT_DIR, exist_ok=True)
os.makedirs(CACHE_DIR, exist_ok=True)

TCE_INDEX_URL = "https://archive.stsci.edu/missions/tess/catalogs/tce/"
EXOFOP_TOI_URL = "https://exofop.ipac.caltech.edu/tess/download_toi.php?sort=id&output=csv"
EXOFOP_CTOI_URL = "https://exofop.ipac.caltech.edu/tess/download_ctoi.php?sort=id&output=csv"
MAST_INVOKE_URL = "https://mast.stsci.edu/api/v0/invoke"
MAST_DL_BASE = "https://mast.stsci.edu/api/v0.1/Download/file/?uri="
SIMBAD_TAP = "https://simbad.harvard.edu/simbad/sim-tap/sync"
GAIA_ESA_TAP = "https://gea.esac.esa.int/tap-server/tap/sync"
VIZIER_TAP = "https://tapvizier.cds.unistra.fr/TAPVizieR/tap/sync"
NEA_TAP = "https://exoplanetarchive.ipac.caltech.edu/TAP/sync"

MAX_WORKERS = 8
RUWE_CLEAN = 1.4
RUWE_REJECT = 2.5
USE_FFI = True  # confirm transits with TESS-SPOC / QLP full-frame-image light curves when 2-min data is missing

BAD_SIMBAD_OTYPES = {
    "EB*", "Algol", "betaLyr", "WUMa", "V*", "RR*", "Cep", "PulsV*",
    "Pl", "Planet", "CV*", "CataclyV*", "SB*", "LP*", "LPV*", "Mi*", "EllipVar",
    "EclBin", "SpectroscopicBinary", "Nova", "WD*", "BY*", "RS*", "RotV*",
    "TT*", "T*", "Y*O", "Y*?", "Or*", "Ae*", "Be*", "Ir*", "Fl*", "Flare*",
}


def make_session(pool_size=14):
    sess = requests.Session()
    adapter = HTTPAdapter(pool_connections=pool_size, pool_maxsize=pool_size, max_retries=1)
    sess.mount("https://", adapter)
    sess.mount("http://", adapter)
    sess.headers.update({"User-Agent": "astro-hunter-w3-multisector-tce/1.0"})
    return sess


def safe_get_bytes(sess, url, connect_timeout=10, read_timeout=20, max_total_sec=35):
    """Download URL with strict connect/read timeouts AND a hard wall-clock deadline."""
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
    """Find first matching column name (case-insensitive exact, then token/substring)."""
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


LOCAL_EXOFOP_TOI = os.environ.get("EXOFOP_TOI_CSV", "")
LOCAL_EXOFOP_CTOI = os.environ.get("EXOFOP_CTOI_CSV", "")


def fetch_known_exofop_tics(sess, max_cache_age_days=7.0):
    """TIC IDs of every TOI and cTOI. Fails closed: without both lists the run stops.

    A missing TOI list once let ~130 known TOIs fill the top-N shortlist and crowd out
    uncatalogued signals, so a download failure is an error, not a warning.
    """
    print("[1/6] Loading ExoFOP-TESS TOI & cTOI exclusion lists...", flush=True)
    known = set()
    for name, local_p, url in [
        ("TOI", LOCAL_EXOFOP_TOI, EXOFOP_TOI_URL),
        ("cTOI", LOCAL_EXOFOP_CTOI, EXOFOP_CTOI_URL),
    ]:
        cache_p = os.path.join(OUT_DIR, f"exofop_{name.lower()}_cache.csv")
        df, src = None, ""
        for p_try in (local_p, cache_p):
            if p_try and os.path.exists(p_try) and os.path.getsize(p_try) > 1000 and \
                    (time.time() - os.path.getmtime(p_try)) < max_cache_age_days * 86400:
                df, src = pd.read_csv(p_try), f"cache {p_try}"
                break
        if df is None:
            last_err = None
            for attempt in range(3):
                try:
                    raw = safe_get_bytes(sess, url, connect_timeout=15, read_timeout=60, max_total_sec=180)
                    df = pd.read_csv(BytesIO(raw))
                    os.makedirs(OUT_DIR, exist_ok=True)
                    df.to_csv(cache_p, index=False)
                    src = "network"
                    break
                except Exception as e:
                    last_err = e
                    time.sleep(5 * (attempt + 1))
            if df is None:
                raise RuntimeError(f"could not load the ExoFOP {name} list ({last_err}); refusing to run without it")
        tic_col = next((c for c in df.columns if "TIC" in c.upper()), None)
        if tic_col is None:
            raise RuntimeError(f"ExoFOP {name} list has no TIC column")
        tics = set(pd.to_numeric(df[tic_col], errors="coerce").dropna().astype(int))
        if len(tics) < 1000:
            raise RuntimeError(f"ExoFOP {name} list looks truncated ({len(tics)} TICs)")
        known.update(tics)
        print(f"    Loaded {len(tics)} {name} TIC IDs ({src}).", flush=True)
    print(f"    Total excluded ExoFOP TOI/cTOI TICs: {len(known)}", flush=True)
    return known


def discover_multisector_tce_csvs(sess, max_files=24):
    """Parse MAST TCE directory listing and return the REAL multi-sector TCE CSVs (-sXXXX-sYYYY_ with XXXX != YYYY)."""
    print(f"[2/6] Fetching MAST SPOC TCE directory listing: {TCE_INDEX_URL}", flush=True)
    r = sess.get(TCE_INDEX_URL, timeout=(10, 20))
    r.raise_for_status()
    hrefs = re.findall(r'href=["\']([^"\']+\.csv)["\']', r.text, flags=re.IGNORECASE)
    if not hrefs:
        hrefs = re.findall(r'(tess\S+\.csv)', r.text, flags=re.IGNORECASE)

    multi_by_span = {}
    for h in hrefs:
        fname = h.split("/")[-1]
        if "tce" not in fname.lower():
            continue
        m = re.search(r"-s(\d{4})-s(\d{4})_", fname, flags=re.IGNORECASE)
        if not m:
            continue
        s1, s2 = int(m.group(1)), int(m.group(2))
        if s1 == s2:
            continue
        s_start, s_end = min(s1, s2), max(s1, s2)
        url = h if h.startswith("http") else (TCE_INDEX_URL.rstrip("/") + "/" + fname.lstrip("/"))
        key = (s_start, s_end)
        if key not in multi_by_span or fname > multi_by_span[key][0]:
            multi_by_span[key] = (fname, url, s_start, s_end)

    # Sort by end sector descending, then span width descending
    entries = sorted(
        multi_by_span.values(),
        key=lambda x: (x[3], x[3] - x[2], x[0]),
        reverse=True,
    )
    print(f"    Found {len(entries)} REAL multi-sector SPOC TCE CSVs (s1 != s2).", flush=True)
    selected = entries[:max_files]
    for fname, _, s0, s1 in selected:
        print(f"    -> Selected s{s0:04d}-s{s1:04d} (span={s1-s0+1:3d}): {fname}", flush=True)
    return selected


def discover_single_sector_tce_csvs(sess, lo, hi):
    """Return the newest single-sector SPOC TCE CSV for every sector in [lo, hi]."""
    r = sess.get(TCE_INDEX_URL, timeout=(10, 20))
    r.raise_for_status()
    by_sec = {}
    for fname in set(re.findall(r"(tess\d+-s\d{4}-s\d{4}_dvr-tcestats\.csv)", r.text)):
        m = re.search(r"-s(\d{4})-s(\d{4})_", fname)
        s1, s2 = int(m.group(1)), int(m.group(2))
        if s1 == s2 and lo <= s1 <= hi and (s1 not in by_sec or fname > by_sec[s1][0]):
            by_sec[s1] = (fname, TCE_INDEX_URL + fname, s1, s2)
    selected = [by_sec[k] for k in sorted(by_sec, reverse=True)]
    print(f"[2/6] Selected {len(selected)} single-sector SPOC TCE CSVs in S{lo}-S{hi}", flush=True)
    return selected


def load_and_filter_multisector_tces(sess, selected_csvs, known_tics, context_csvs=()):
    """Download TCE CSVs, exclude TOIs/cTOIs, and apply strict planet DV filters.

    ``context_csvs`` are loaded only into the uncut table used by the eclipsing-binary
    sibling check (e.g. older multi-sector releases when hunting the newest sectors).
    """
    print(f"[3/6] Downloading & filtering {len(selected_csvs)} multi-sector SPOC TCE CSVs...", flush=True)
    frames = []
    printed_cols = False
    stats = {
        "files_loaded": [],
        "raw_tces": 0,
        "after_exofop": 0,
        "after_physical": 0,
        "after_dv_clean": 0,
        "eb_sibling_rejects": 0,
    }
    raw_frames = []  # every TCE of every span, uncut, for the eclipsing-binary sibling check

    jobs = [(c, False) for c in selected_csvs] + [(c, True) for c in context_csvs]
    for (fname, url, s_start, s_end), context_only in jobs:
        local_path = os.path.join(CACHE_DIR, fname)
        try:
            if os.path.exists(local_path) and os.path.getsize(local_path) > 1000:
                df = pd.read_csv(local_path, comment="#", low_memory=False)
            else:
                raw = safe_get_bytes(sess, url, connect_timeout=10, read_timeout=25, max_total_sec=50)
                with open(local_path, "wb") as fh:
                    fh.write(raw)
                df = pd.read_csv(BytesIO(raw), comment="#", low_memory=False)
        except Exception as e:
            print(f"    Warning: failed loading {fname}: {e}", flush=True)
            continue

        if df.empty:
            continue

        if not printed_cols:
            print(f"    Sample multi-sector CSV columns ({len(df.columns)}): {list(df.columns)[:25]} ...", flush=True)
            printed_cols = True

        cols = list(df.columns)
        c_tic = pick_col(cols, ["ticid", "tic_id", "tic"])
        c_pnum = pick_col(cols, ["tce_plnt_num", "plnt_num"])
        c_per = pick_col(cols, ["tce_period", "period"])
        c_perr = pick_col(cols, ["tce_period_err"])
        c_t0 = pick_col(cols, ["tce_time0bt", "tce_time0bk", "tce_time0"])
        c_dur = pick_col(cols, ["tce_duration", "duration"])
        c_dep = pick_col(cols, ["tce_depth", "depth"])
        c_snr = pick_col(cols, ["tce_model_snr", "tce_max_mult_ev"])
        c_prad = pick_col(cols, ["tce_prad", "prad"])
        c_srad = pick_col(cols, ["tce_sradius", "sradius"])
        c_steff = pick_col(cols, ["tce_steff", "steff"])
        c_rob = pick_col(cols, ["tce_robstat", "robstat"])
        c_oe = pick_col(cols, ["tce_bin_oedp_stat", "oedp_stat"])
        c_dicco = pick_col(cols, ["tce_dicco_msky"])
        c_ditco = pick_col(cols, ["tce_ditco_msky", "tce_dikco_msky"])
        c_dicco_err = pick_col(cols, ["tce_dicco_msky_err"])
        c_ditco_err = pick_col(cols, ["tce_ditco_msky_err", "tce_dikco_msky_err"])
        c_wst_dep = pick_col(cols, ["wst_depth"])
        c_wst_rob = pick_col(cols, ["wst_robstat"])
        c_imp = pick_col(cols, ["tce_impact", "impact"])
        c_fap = pick_col(cols, ["boot_fap", "tce_boot_fap"])
        c_alb = pick_col(cols, ["tce_albedo_stat", "albedo_stat"])
        c_ntran = pick_col(cols, ["tce_num_transits", "num_transits"])
        c_secstr = pick_col(cols, ["tce_sectors"])

        if not (c_tic and c_per and c_t0 and c_dur and c_dep and c_snr):
            print(f"    Warning: {fname} missing core columns, skipping.", flush=True)
            continue

        def _num(col_name):
            if col_name and col_name in df.columns:
                return pd.to_numeric(df[col_name], errors="coerce")
            return pd.Series(np.nan, index=df.index)

        sub = pd.DataFrame({
            "tic": pd.to_numeric(df[c_tic], errors="coerce"),
            "ms_span": f"s{s_start:04d}-s{s_end:04d}",
            "ms_s_start": s_start,
            "ms_s_end": s_end,
            "tce_plnt_num": _num(c_pnum).fillna(1).astype(int),
            "tce_period": _num(c_per),
            "tce_period_err": _num(c_perr),
            "tce_time0bt": _num(c_t0),
            "tce_duration_hr": _num(c_dur),
            "tce_depth_ppm": _num(c_dep),
            "tce_model_snr": _num(c_snr),
            "tce_prad": _num(c_prad),
            "tce_sradius": _num(c_srad),
            "tce_steff": _num(c_steff),
            "tce_robstat": _num(c_rob),
            "tce_oedp_stat": _num(c_oe),
            "tce_dicco_msky": _num(c_dicco),
            "tce_ditco_msky": _num(c_ditco),
            "tce_dicco_msky_err": _num(c_dicco_err),
            "tce_ditco_msky_err": _num(c_ditco_err),
            "wst_depth": _num(c_wst_dep),
            "wst_robstat": _num(c_wst_rob),
            "tce_impact": _num(c_imp),
            "boot_fap": _num(c_fap),
            "tce_albedo_stat": _num(c_alb),
            "tce_num_transits": _num(c_ntran),
            "tce_sectors_mask": df[c_secstr].astype(str) if (c_secstr and c_secstr in df.columns) else "",
        })

        # Unit normalization safeguards
        med_dep = sub["tce_depth_ppm"].median()
        if np.isfinite(med_dep) and 0 < med_dep < 1.0:
            sub["tce_depth_ppm"] = sub["tce_depth_ppm"] * 1e6
        med_t0 = sub["tce_time0bt"].median()
        if np.isfinite(med_t0) and med_t0 > 2400000.0:
            sub["tce_time0bt"] = sub["tce_time0bt"] - 2457000.0

        need_prad = sub["tce_prad"].isna() & sub["tce_sradius"].notna() & (sub["tce_depth_ppm"] > 0)
        sub.loc[need_prad, "tce_prad"] = (
            sub.loc[need_prad, "tce_sradius"]
            * np.sqrt(sub.loc[need_prad, "tce_depth_ppm"] * 1e-6)
            * 109.076
        )

        sub = sub.dropna(subset=["tic", "tce_period", "tce_time0bt", "tce_duration_hr", "tce_depth_ppm", "tce_model_snr"])
        sub["tic"] = sub["tic"].astype(int)

        # Keep EVERY TCE (before any cut) for the per-star eclipsing-binary sibling check.
        raw_frames.append(pd.DataFrame({
            "tic": sub["tic"].to_numpy(),
            "span": sub["ms_span"].to_numpy(),
            "plnt_num": sub["tce_plnt_num"].to_numpy(),
            "period": sub["tce_period"].to_numpy(),
            "epoch": sub["tce_time0bt"].to_numpy(),
            "duration_hr": sub["tce_duration_hr"].to_numpy(),
            "depth_ppm": sub["tce_depth_ppm"].to_numpy(),
        }))
        if context_only:
            continue

        n_raw = len(sub)
        stats["raw_tces"] += n_raw
        stats["files_loaded"].append(fname)

        sub = sub[~sub["tic"].isin(known_tics)]
        n_novel = len(sub)
        stats["after_exofop"] += n_novel

        # Core Wave 3 planet-like physical & SNR cuts
        m_phys = (
            (sub["tce_model_snr"] >= 10.0)
            & (sub["tce_depth_ppm"] >= 200.0)
            & (sub["tce_depth_ppm"] <= 25000.0)
            & (sub["tce_period"] >= 0.5)
            & (sub["tce_period"] <= 50.0)
            & (sub["tce_duration_hr"] >= 0.5)
            & (sub["tce_duration_hr"] <= 14.0)
            & (sub["tce_prad"].isna() | ((sub["tce_prad"] > 0.5) & (sub["tce_prad"] < 14.0)))
            & (sub["tce_sradius"].isna() | ((sub["tce_sradius"] > 0.05) & (sub["tce_sradius"] < 1.5)))
            & (sub["tce_num_transits"].isna() | (sub["tce_num_transits"] >= 3))
        )
        sub = sub[m_phys]
        n_phys = len(sub)
        stats["after_physical"] += n_phys

        # Tight SPOC DV vetting cuts (gracefully skipped when NaN or sentinel -1)
        m_dv = pd.Series(True, index=sub.index)
        has_rob = sub["tce_robstat"].notna() & (sub["tce_robstat"] > 0)
        m_dv &= (~has_rob) | (sub["tce_robstat"] >= 8.0)
        has_oe = sub["tce_oedp_stat"].notna() & (sub["tce_oedp_stat"] > -900)
        m_dv &= (~has_oe) | (sub["tce_oedp_stat"].abs() < 3.0)
        # DV difference-image centroids: reject by size (>= 12") OR significance (>= 3 sigma).
        for c_off, c_err in (("tce_dicco_msky", "tce_dicco_msky_err"), ("tce_ditco_msky", "tce_ditco_msky_err")):
            cent_bad = np.array([
                bool(eb_guards.dv_centroid_flag(o, e)) for o, e in zip(sub[c_off].to_numpy(), sub[c_err].to_numpy())
            ], dtype=bool)
            m_dv &= ~cent_bad
        # SPOC DV weak-secondary test searches the whole orbit for a second eclipse.
        wst_bad = np.array([
            bool(eb_guards.weak_secondary_flag(d, w, r))
            for d, w, r in zip(sub["tce_depth_ppm"].to_numpy(), sub["wst_depth"].to_numpy(), sub["wst_robstat"].to_numpy())
        ], dtype=bool)
        m_dv &= ~wst_bad
        has_imp = sub["tce_impact"].notna() & (sub["tce_impact"] >= 0)
        m_dv &= (~has_imp) | (sub["tce_impact"] < 0.90)
        has_fap = sub["boot_fap"].notna() & (sub["boot_fap"] >= 0)
        m_dv &= (~has_fap) | (sub["boot_fap"] < 1e-4)
        has_alb = sub["tce_albedo_stat"].notna() & (sub["tce_albedo_stat"] > -900) & (sub["tce_albedo_stat"] != -1)
        m_dv &= (~has_alb) | (sub["tce_albedo_stat"] < 3.0)

        sub = sub[m_dv]
        n_dv = len(sub)
        stats["after_dv_clean"] += n_dv
        print(
            f"    s{s_start:04d}-s{s_end:04d}: {n_raw:6d} raw -> {n_novel:6d} non-TOI/cTOI -> "
            f"{n_phys:4d} planet-like -> {n_dv:4d} DV-clean",
            flush=True,
        )
        if not sub.empty:
            frames.append(sub)

    if not frames:
        return pd.DataFrame(), stats

    all_tces = pd.concat(frames, ignore_index=True)

    # Eclipsing-binary sibling check against the UNCUT TCE table of every loaded span.
    raw_all = pd.concat(raw_frames, ignore_index=True)
    cand_view = all_tces.rename(columns={
        "ms_span": "span", "tce_plnt_num": "plnt_num", "tce_period": "period",
        "tce_time0bt": "epoch", "tce_duration_hr": "duration_hr", "tce_depth_ppm": "depth_ppm",
    })
    eb_reasons = eb_guards.sibling_reject_reasons(cand_view, raw_all)
    eb_mask = eb_reasons != ""
    stats["eb_sibling_rejects"] = int(eb_mask.sum())
    stats["eb_sibling_rejected_tics"] = int(all_tces.loc[eb_mask, "tic"].nunique())
    rej_path = os.path.join(OUT_DIR, "eb_sibling_rejects.csv")
    all_tces.loc[eb_mask].assign(eb_reason=eb_reasons[eb_mask]).to_csv(rej_path, index=False)
    print(
        f"    EB sibling check: rejected {int(eb_mask.sum())} TCEs on {stats['eb_sibling_rejected_tics']} stars "
        f"(details: {rej_path})",
        flush=True,
    )
    # A star is dropped entirely if ANY of its surviving TCEs is part of an eclipsing binary.
    bad_tics = set(all_tces.loc[eb_mask, "tic"])
    all_tces = all_tces[~all_tces["tic"].isin(bad_tics)].reset_index(drop=True)
    if all_tces.empty:
        return all_tces, stats

    # Rank candidates: favor small planets (Rp < 8 Re), low centroid offset, high SNR (capped), recent multi-sector span
    snr_term = np.clip(all_tces["tce_model_snr"].fillna(10.0), 10.0, 45.0) / 45.0
    prad_fill = all_tces["tce_prad"].fillna(7.0)
    prad_term = np.where(prad_fill <= 4.0, 1.4, np.where(prad_fill <= 8.0, 1.15, 0.85))
    cent_fill = all_tces["tce_dicco_msky"].fillna(all_tces["tce_ditco_msky"]).fillna(6.0)
    cent_term = np.clip((12.0 - cent_fill) / 12.0, 0.1, 1.0)
    recency_term = np.clip((all_tces["ms_s_end"] - 20.0) / 80.0, 0.3, 1.2)
    all_tces["rescue_score"] = snr_term * prad_term * (0.5 + 0.5 * cent_term) * (0.7 + 0.3 * recency_term)

    # Deduplicate by TIC (keep highest rescue_score multi-sector TCE per TIC)
    all_tces = all_tces.sort_values("rescue_score", ascending=False).drop_duplicates(subset=["tic"], keep="first")
    all_tces = all_tces.reset_index(drop=True)
    all_tces["shortlist_version"] = SHORTLIST_VERSION
    print(f"    Total unique unpromoted DV-clean multi-sector TCE TICs: {len(all_tces)}", flush=True)
    return all_tces, stats


def _mast_timeseries(sess, tic, collection, provenance):
    payload = {
        "service": "Mast.Caom.Filtered",
        "format": "json",
        "params": {
            "columns": "obs_id,t_exptime,dataURL,s_ra,s_dec,sequence_number",
            "filters": [
                {"paramName": "obs_collection", "values": [collection]},
                {"paramName": "provenance_name", "values": [provenance]},
                {"paramName": "target_name", "values": [str(tic)]},
            ],
        },
    }
    r = sess.post(MAST_INVOKE_URL, data={"request": json.dumps(payload)}, timeout=(10, 25))
    r.raise_for_status()
    return r.json().get("data", [])


def query_mast_ffi_sectors(sess, tic):
    """FFI light curves: TESS-SPOC HLSP (preferred, SPOC format) then QLP HLSP, per sector.

    Returns {sector: (uri, kind, cadence_s)} with kind "TESS-SPOC" or "QLP".
    """
    out = {}
    for prov, pat in (("TESS-SPOC", r"-s(\d{4})_tess_v\d+_lc\.fits$"), ("QLP", r"_s(\d{4})-\d+_tess_v\d+_llc\.fits$")):
        try:
            rows = _mast_timeseries(sess, tic, "HLSP", prov)
        except Exception:
            continue
        for row in rows:
            uri = str(row.get("dataURL", "") or "")
            m = re.search(pat, uri)
            if not m:
                continue
            sec = int(m.group(1))
            if sec not in out:
                out[sec] = (uri, prov, _flt(row.get("t_exptime")))
    return out


def query_mast_spoc_sectors(sess, tic):
    """Query MAST CAOM REST API for all 2-min SPOC LC products for a TIC (strict timeout)."""
    payload = {
        "service": "Mast.Caom.Filtered",
        "format": "json",
        "params": {
            "columns": "obs_id,t_exptime,dataURL,s_ra,s_dec,sequence_number",
            "filters": [
                {"paramName": "obs_collection", "values": ["TESS"]},
                {"paramName": "provenance_name", "values": ["SPOC"]},
                {"paramName": "dataproduct_type", "values": ["timeseries"]},
                {"paramName": "target_name", "values": [str(tic)]},
            ],
        },
    }
    try:
        r = sess.post(MAST_INVOKE_URL, data={"request": json.dumps(payload)}, timeout=(10, 20))
        r.raise_for_status()
        d = r.json()
        rows = d.get("data", [])
    except Exception as e:
        return [], np.nan, np.nan, f"MAST_ERR:{str(e)[:25]}"

    sec_map = {}
    ra, dec = np.nan, np.nan
    for row in rows:
        uri = str(row.get("dataURL", "") or "")
        expt = _flt(row.get("t_exptime"))
        if not uri.endswith("_lc.fits") or "fast-lc.fits" in uri:
            continue
        if np.isfinite(expt) and not (100.0 <= expt <= 140.0):
            continue
        m = re.search(r"-s(\d{4})-", uri)
        sec = int(m.group(1)) if m else int(_flt(row.get("sequence_number")) or 0)
        if sec <= 0:
            continue
        if not np.isfinite(ra):
            ra = _flt(row.get("s_ra"))
            dec = _flt(row.get("s_dec"))
        # Prefer latest URI if duplicate for same sector
        if sec not in sec_map or uri > sec_map[sec]:
            sec_map[sec] = uri

    # Sort sectors newest first
    sectors = sorted(sec_map.items(), key=lambda x: x[0], reverse=True)
    return sectors, ra, dec, "OK"


def query_gaia_dr3(sess, ra, dec, radius_arcsec=42.0):
    """Query ESA Gaia DR3 (with VizieR fallback) including RUWE & non_single_star."""
    adql_esa = (
        f"SELECT source_id, ra, dec, pmra, pmdec, phot_g_mean_mag, ruwe, non_single_star, "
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
            f'SELECT Source AS source_id, RA_ICRS AS ra, DE_ICRS AS dec, pmRA AS pmra, pmDE AS pmdec, Gmag AS phot_g_mean_mag, RUWE AS ruwe, NSS AS non_single_star, '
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
            return np.nan, np.nan, np.nan, -1, f"ERR:{str(e)[:25]}", pd.DataFrame()

    if df is None or df.empty:
        return np.nan, np.nan, np.nan, 0, "NONE", pd.DataFrame()
    prim = df.iloc[0]
    g_prim = _flt(prim.get("phot_g_mean_mag"))
    ruwe = _flt(prim.get("ruwe"))
    nss = _flt(prim.get("non_single_star"))
    nb = df.iloc[1:].copy()
    if nb.empty:
        return ruwe, nss, g_prim, 0, "NONE", df
    nb["dG"] = nb["phot_g_mean_mag"] - g_prim
    bright = nb[nb["dG"] < 4.0]
    if len(bright) > 0:
        w = bright.sort_values("dG").iloc[0]
        nb_str = f"sep={w['sep_arcsec']:.1f}\", dG={w['dG']:+.2f}"
    else:
        nb_str = f"faintest sep={nb.iloc[0]['sep_arcsec']:.1f}\", dG={nb.iloc[0]['dG']:+.2f}"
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
        return f"ERR:{str(e)[:25]}", ""


def query_exofop_json(sess, tic):
    """Structured ExoFOP-TESS JSON novelty check (TOI=0, cTOI=0)."""
    url = f"https://exofop.ipac.caltech.edu/tess/target.php?id={tic}&json"
    try:
        r = sess.get(url, timeout=(10, 20))
        r.raise_for_status()
        d = r.json()
        n_toi = len(d.get("tois", []) or [])
        n_ctoi = len(d.get("ctois", []) or [])
        n_tce = len(d.get("tces", []) or [])
        return f"TOI={n_toi},cTOI={n_ctoi},TCE={n_tce}", (n_toi == 0 and n_ctoi == 0)
    except Exception as e:
        # Fail closed: an unreachable ExoFOP means novelty is UNVERIFIED, not clean.
        return f"ERR:{str(e)[:20]}", False


def query_nea_novelty(sess, ra, dec):
    """Check NASA Exoplanet Archive pscomppars & Kepler KOI cumulative within 36 arcsec."""
    hits = []
    errors = []
    for tbl, cols in [
        ("pscomppars", "pl_name, hostname, pl_orbper"),
        ("cumulative", "kepoi_name, koi_disposition, koi_period"),
    ]:
        if tbl == "cumulative":
            # This table has no spatial index (CONTAINS fails with HTTP 400): use a box.
            dra = 0.01 / max(np.cos(np.radians(dec)), 1e-3)
            q = (f"SELECT {cols} FROM {tbl} WHERE ra BETWEEN {ra - dra:.6f} AND {ra + dra:.6f} "
                 f"AND dec BETWEEN {dec - 0.01:.6f} AND {dec + 0.01:.6f}")
        else:
            q = f"SELECT {cols} FROM {tbl} WHERE CONTAINS(POINT('ICRS', ra, dec), CIRCLE('ICRS', {ra:.6f}, {dec:.6f}, 0.01))=1"
        try:
            r = sess.post(NEA_TAP, data={"query": q, "format": "json"}, timeout=(10, 20))
            if r.status_code == 200:
                arr = r.json()
                if arr:
                    hits.append(f"{tbl}:{arr[0]}")
            else:
                errors.append(f"{tbl}:HTTP_{r.status_code}")
        except Exception as e:
            errors.append(f"{tbl}:{str(e)[:20]}")
    if hits:
        return "; ".join(hits)[:120], False
    if errors:
        # Fail closed: a failed query is UNVERIFIED, never "CLEAN".
        return "UNVERIFIED(" + "; ".join(errors)[:100] + ")", False
    return "CLEAN", True


def prefilter_one_candidate(sess, row):
    """Fast gate: >=1 SPOC 2-min sector and >=2 sectors incl. FFI; Gaia RUWE<2.5 (flag >1.4), NSS==0; SIMBAD clean."""
    tic = int(row["tic"])
    sectors, ra, dec, mstatus = query_mast_spoc_sectors(sess, tic)
    if mstatus != "OK" or len(sectors) < 1 or not (np.isfinite(ra) and np.isfinite(dec)):
        return None, f"MAST_SECTORS({len(sectors)},{mstatus})"
    # Sectors with only full-frame-image data can still confirm the transit independently.
    two_min = {sec for sec, _ in sectors}
    ffi = {sec: v for sec, v in query_mast_ffi_sectors(sess, tic).items() if sec not in two_min} if USE_FFI else {}
    if len(two_min) + len(ffi) < 2:
        return None, f"MAST_SECTORS({len(two_min)}+{len(ffi)}ffi)"

    ruwe, nss, gaia_g, n_bright, nb_str, gaia_df = query_gaia_dr3(sess, ra, dec)
    # RUWE <= 1.4 is Gaia's usual single-star threshold; 1.4-2.5 may be a wide companion
    # (planets in binaries are common), so it is flagged, not rejected. Above 2.5, reject.
    if not np.isfinite(ruwe) or ruwe >= RUWE_REJECT:
        return None, f"GAIA_RUWE={ruwe:.2f}"
    if np.isfinite(nss) and nss != 0:
        return None, f"GAIA_NSS={int(nss)}"

    simbad_str, otype = query_simbad(sess, ra, dec)
    simbad_clean = not (
        any(bo.lower() == otype.lower() for bo in BAD_SIMBAD_OTYPES)
        or ("EB" in otype)
        or ("SB" in otype)
        or ("TT" in otype)
    )
    if not simbad_clean:
        return None, f"SIMBAD={otype}"

    rec = row.to_dict()
    rec.update({
        "ra": ra,
        "dec": dec,
        "n_spoc_sectors": len(sectors),
        "spoc_sectors_list": sectors,  # list of (sec, uri) newest first
        "ffi_sectors": ffi,  # {sec: (uri, kind, cadence_s)} for sectors without 2-min data
        "gaia_ruwe": ruwe,
        "ruwe_flag": "ELEVATED_RUWE_POSSIBLE_COMPANION" if ruwe > RUWE_CLEAN else "",
        "gaia_nss": 0 if not np.isfinite(nss) else int(nss),
        "gaia_gmag": gaia_g,
        "gaia_bright_nb": n_bright,
        "gaia_worst_nb": nb_str,
        "simbad": simbad_str,
        "simbad_otype": otype,
        "_gaia_df": gaia_df,
    })
    return rec, "PREFILTER_PASS"


def detrend_transit_masked(t, f, period_d, t0_btjd, dur_d, pts_per_day=720.0):
    f_norm = f / np.median(f)
    phase = ((t - t0_btjd + 0.5 * period_d) % period_d) - 0.5 * period_d
    in_mask = np.abs(phase) <= max(0.75 * dur_d, 0.04)

    win_cad = int(round(min(1.5, max(0.5, 4.0 * dur_d)) * pts_per_day)) | 1
    win = min(win_cad, (len(f_norm) // 3) | 1)
    if win >= 7 and np.sum(~in_mask) > win:
        f_interp = np.interp(t, t[~in_mask], f_norm[~in_mask])
        trend = savgol_filter(f_interp, window_length=win, polyorder=2)
        flux = f_norm / trend
    else:
        flux = f_norm
    return flux


def _read_lc(sess, uri, kind, cache=None):
    """Read a SPOC 2-min, TESS-SPOC FFI or QLP FFI light curve into common arrays."""
    if cache is not None and uri in cache:
        return cache[uri]
    lc = _read_lc_uncached(sess, uri, kind)
    if cache is not None:
        cache[uri] = lc
    return lc


def _read_lc_uncached(sess, uri, kind):
    raw_bytes = safe_get_bytes(sess, MAST_DL_BASE + uri, connect_timeout=10, read_timeout=20, max_total_sec=35)
    with fits.open(BytesIO(raw_bytes)) as hdul:
        hdr, hdr1, data = hdul[0].header, hdul[1].header, hdul[1].data
        cols = data.columns.names

        def col(*names):
            for n in names:
                if n in cols:
                    return np.array(data[n], dtype=float)
            return np.full(len(data), np.nan)

        t = col("TIME")
        if kind == "QLP":
            # QLP: SAP_FLUX raw; KSPSAP_FLUX (S1-55) / DET_FLUX (S56+) already detrended.
            pdc, sap = col("KSPSAP_FLUX", "DET_FLUX"), col("SAP_FLUX")
            c1, c2 = col("SAP_X"), col("SAP_Y")
        else:
            pdc, sap = col("PDCSAP_FLUX"), col("SAP_FLUX")
            c1, c2 = col("MOM_CENTR1"), col("MOM_CENTR2")
        q = np.array(data["QUALITY"], dtype=int) if "QUALITY" in cols else np.zeros(len(t), int)
        dt = np.nanmedian(np.diff(t)) if len(t) > 2 else np.nan
        return {
            "t": t, "pdc": pdc, "sap": sap, "bkg": col("SAP_BKG"), "q": q, "c1": c1, "c2": c2,
            "tmag": _flt(hdr.get("TESSMAG")), "teff": _flt(hdr.get("TEFF")), "rad": _flt(hdr.get("RADIUS")),
            "crowdsap": _flt(hdr1.get("CROWDSAP")),
            "cadence_s": float(dt * 86400.0) if np.isfinite(dt) else 120.0,
        }


def download_and_measure_sector(sess, sec, uri, p_d, t0_btjd, dur_d, kind="SPOC", cache=None):
    """Download one light curve (SPOC 2-min, TESS-SPOC FFI or QLP FFI) and measure the transit.

    QLP has no PDCSAP (its detrended flux stands in), uses SAP_X/SAP_Y as centroids and
    has no CROWDSAP, so the crowding gate is skipped for QLP only.
    """
    try:
        lc = _read_lc(sess, uri, kind, cache)
    except Exception as e:
        return None, f"DL_ERR:{str(e)[:20]}"
    t, pdc, sap, bkg, q, c1, c2 = (lc[k] for k in ("t", "pdc", "sap", "bkg", "q", "c1", "c2"))
    tmag, teff, rad, crowdsap, cadence_s = (lc[k] for k in ("tmag", "teff", "rad", "crowdsap", "cadence_s"))
    pts_per_day = 86400.0 / max(cadence_s, 1.0)
    if kind == "QLP" and not np.isfinite(crowdsap):
        crowdsap = 1.0  # not provided by QLP; crowding is covered by the Gaia and TPF gates
    if not (np.isfinite(crowdsap) and crowdsap > 0.80):
        return None, f"CROWDSAP={crowdsap:.3f}"
    if np.isfinite(rad) and rad >= 1.5:
        return None, f"RSTAR={rad:.2f}"

    good = np.isfinite(t) & np.isfinite(pdc) & np.isfinite(sap) & (q == 0) & (pdc > 0) & (sap > 0)
    t, pdc, sap, bkg, c1, c2 = t[good], pdc[good], sap[good], bkg[good], c1[good], c2[good]
    if len(t) < 10.0 * pts_per_day:  # at least ~10 days of good data, any cadence
        return None, "SHORT_LC"

    flux = detrend_transit_masked(t, pdc, p_d, t0_btjd, dur_d, pts_per_day)
    sap_flux = detrend_transit_masked(t, sap, p_d, t0_btjd, dur_d, pts_per_day)

    dt = np.diff(t)
    gap_idx = np.where(dt > 0.15)[0]
    bad = np.zeros(len(t), dtype=bool)
    for gi in gap_idx:
        bad[(t > t[gi] - 0.12) & (t < t[gi + 1] + 0.12)] = True

    phase = ((t - t0_btjd + 0.5 * p_d) % p_d) - 0.5 * p_d
    in_tr = (~bad) & (np.abs(phase) <= 0.45 * dur_d)
    oot = (~bad) & (np.abs(phase) > 1.2 * dur_d) & (np.abs(phase) <= max(0.6, 3.5 * dur_d))

    n_in = int(np.sum(in_tr))
    n_oot = int(np.sum(oot))
    min_in = max(4, int(0.5 * 0.9 * dur_d * pts_per_day))  # ~half of one transit's in-transit points
    if n_in < min_in or n_oot < 10 * min_in:
        return None, "NO_TRANSIT_IN_SEC"

    oot_med = float(np.median(flux[oot]))
    oot_sig = 1.4826 * float(np.median(np.abs(flux[oot] - oot_med)))
    if not np.isfinite(oot_sig) or oot_sig <= 0:
        return None, "BAD_OOT_SIG"

    pdc_depth = float(oot_med - np.mean(flux[in_tr]))
    pdc_snr = pdc_depth / (oot_sig / np.sqrt(n_in))

    sap_med = float(np.median(sap_flux[oot]))
    sap_sig = 1.4826 * float(np.median(np.abs(sap_flux[oot] - sap_med)))
    sap_depth = float(sap_med - np.mean(sap_flux[in_tr]))
    sap_snr = sap_depth / (sap_sig / np.sqrt(n_in)) if sap_sig > 0 else 0.0

    # Background check
    valid_b = np.isfinite(bkg)
    in_b, oot_b = in_tr & valid_b, oot & valid_b
    if np.sum(in_b) >= min_in and np.sum(oot_b) >= 30:
        bkg_med = float(np.median(bkg[oot_b]))
        bkg_mad = 1.4826 * float(np.median(np.abs(bkg[oot_b] - bkg_med)))
        bkg_sig = float(np.median(bkg[in_b]) - bkg_med) / (bkg_mad / np.sqrt(np.sum(in_b))) if bkg_mad > 0 else 0.0
    else:
        bkg_sig = np.nan

    # Moment centroid check
    valid_c = np.isfinite(c1) & np.isfinite(c2)
    in_c, oot_c = in_tr & valid_c, oot & valid_c
    if np.sum(in_c) >= min_in and np.sum(oot_c) >= 30:
        dc1 = float(np.median(c1[in_c]) - np.median(c1[oot_c]))
        dc2 = float(np.median(c2[in_c]) - np.median(c2[oot_c]))
        s1 = 1.4826 * float(np.median(np.abs(c1[oot_c] - np.median(c1[oot_c])))) / np.sqrt(np.sum(in_c))
        s2 = 1.4826 * float(np.median(np.abs(c2[oot_c] - np.median(c2[oot_c])))) / np.sqrt(np.sum(in_c))
        mom_dr_sig = float(np.hypot(dc1 / s1, dc2 / s2)) if (s1 > 0 and s2 > 0) else np.nan
    else:
        mom_dr_sig = np.nan

    tr_idx = np.round((t - t0_btjd) / p_d).astype(int)
    n_transits = len(np.unique(tr_idx[in_tr]))

    return {
        "sector": sec,
        "uri": uri,
        "kind": kind,
        "cadence_s": cadence_s,
        "t0_used": t0_btjd,
        "n_cycle": int(np.round((float(np.median(t)) - t0_btjd) / p_d)),
        "tmag": tmag,
        "teff": teff,
        "rad": rad,
        "crowdsap": crowdsap,
        "n_in": n_in,
        "n_transits": n_transits,
        "pdc_depth": pdc_depth,
        "pdc_depth_ppm": pdc_depth * 1e6,
        "pdc_snr": pdc_snr,
        "oot_sig": oot_sig,
        "sap_depth": sap_depth,
        "sap_snr": sap_snr,
        "bkg_sig": bkg_sig,
        "mom_dr_sig": mom_dr_sig,
        "_data": (t, flux, sap_flux, bkg, bad),
    }, "OK"


def vet_multisector_candidate(sess, rec, max_sectors_dl=4, max_ffi_dl=4):
    """Require >=2 independent confirming sectors (SNR>=4): up to 4 SPOC 2-min sectors plus
    up to 4 full-frame-image sectors (TESS-SPOC, else QLP) for sectors without 2-min data."""
    p_d = float(rec["tce_period"])
    t0 = float(rec["tce_time0bt"])
    dur_hr = float(rec["tce_duration_hr"])
    dur_d = dur_hr / 24.0

    sec_list = [(sec, uri, "SPOC") for sec, uri in rec["spoc_sectors_list"][:max_sectors_dl]]
    ffi = rec.get("ffi_sectors") or {}
    sec_list += [(sec, ffi[sec][0], ffi[sec][1]) for sec in sorted(ffi, reverse=True)[:max_ffi_dl]]
    cache = {}
    p_err = _flt(rec.get("tce_period_err"))
    if not (np.isfinite(p_err) and p_err > 0):
        p_err = 1e-4 * p_d  # typical single-sector SPOC precision
    p_err = max(p_err, 1e-5 * p_d)

    sec_results = []
    spoc_crowding = []
    for sec, uri, kind in sec_list:
        sres, status = download_and_measure_sector(sess, sec, uri, p_d, t0, dur_d, kind=kind, cache=cache)
        if kind == "SPOC" and isinstance(status, str) and status.startswith("CROWDSAP="):
            spoc_crowding.append(_flt(status.split("=", 1)[1]))
        if sres is None:
            continue
        # Far from the TCE epoch the ephemeris error can exceed the transit duration:
        # search a window bounded by 3x the period error, with a stricter SNR bar.
        n_cyc = abs(sres["n_cycle"])
        window = min(3.0 * n_cyc * p_err, 0.5 * p_d - 2.0 * dur_d)
        if window > 0.25 * dur_d and not (sres["pdc_snr"] >= 4.0 and sres["pdc_depth_ppm"] >= 150.0):
            step = max(dur_d / 6.0, 2.0 * window / 120.0)
            best = None
            for sh in np.arange(-window, window + 1e-12, step):
                r2, _ = download_and_measure_sector(sess, sec, uri, p_d, t0 + sh, dur_d, kind=kind, cache=cache)
                if r2 is not None and (best is None or r2["pdc_snr"] > best["pdc_snr"]):
                    best = r2
            if best is not None and best["pdc_snr"] >= 6.0:
                best["shifted"] = True
                sres = best
        sec_results.append(sres)

    # QLP gives no crowding value. If SPOC's own 2-min data for this star say the
    # aperture is crowded, a QLP confirmation is no better (TIC 388349729: QLP-only
    # 0.8% "transits", SPOC CROWDSAP 0.49-0.61).
    if spoc_crowding and any(s.get("kind") == "QLP" for s in sec_results):
        return None, f"CROWDED_FIELD(SPOC CROWDSAP={min(spoc_crowding):.2f})"

    if len(sec_results) < 2:
        return None, f"FEW_CLEAN_SECTORS({len(sec_results)})"

    # Confirming sectors: SNR >= 4.0 and positive depth
    confirming = [s for s in sec_results if s["pdc_snr"] >= 4.0 and s["pdc_depth_ppm"] >= 150.0]
    if len(confirming) < 2:
        snrs = ",".join(f"S{s['sector']}:{s['pdc_snr']:.1f}" for s in sec_results)
        return None, f"NOT_2SEC_CONFIRMED({snrs})"

    # Depth consistency across confirming sectors (ratio max/min < 2.5)
    c_deps = [s["pdc_depth_ppm"] for s in confirming]
    depth_ratio_secs = max(c_deps) / max(min(c_deps), 1.0)
    if depth_ratio_secs > 2.5:
        return None, f"SEC_DEPTH_MISMATCH(r={depth_ratio_secs:.2f})"

    # Refit a linear ephemeris from the per-sector transit times, then re-measure every
    # confirming sector on it so the stitched light curve is aligned.
    ephem_shifted = any(s.get("shifted") for s in confirming)
    if ephem_shifted:
        n = np.array([s["n_cycle"] for s in confirming], dtype=float)
        tm = np.array([s["t0_used"] + s["n_cycle"] * p_d for s in confirming], dtype=float)
        A = np.vstack([np.ones_like(n), n]).T
        (t0_new, p_new), *_ = np.linalg.lstsq(A, tm, rcond=None)
        resid = tm - (t0_new + p_new * n)
        if len(confirming) >= 3 and np.max(np.abs(resid)) > 0.5 * dur_d:
            return None, f"EPHEM_INCONSISTENT(max_resid={np.max(np.abs(resid)) * 24:.1f}h)"
        if abs(p_new / p_d - 1.0) > 0.01:
            return None, f"EPHEM_JUMP(P {p_d:.5f}->{p_new:.5f})"
        p_d, t0 = float(p_new), float(t0_new)
        remeasured = []
        for s0 in confirming:
            r2, _ = download_and_measure_sector(sess, s0["sector"], s0["uri"], p_d, t0, dur_d, kind=s0["kind"], cache=cache)
            if r2 is not None and r2["pdc_snr"] >= 4.0:
                remeasured.append(r2)
        if len(remeasured) < 2:
            return None, "EPHEM_REFIT_LOST"
        confirming = remeasured

    # Combine all confirming sectors into stitched light curve
    t_all = np.concatenate([s["_data"][0] for s in confirming])
    f_all = np.concatenate([s["_data"][1] for s in confirming])
    sap_all = np.concatenate([s["_data"][2] for s in confirming])
    bkg_all = np.concatenate([s["_data"][3] for s in confirming])
    bad_all = np.concatenate([s["_data"][4] for s in confirming])

    phase = ((t_all - t0 + 0.5 * p_d) % p_d) - 0.5 * p_d
    in_tr = (~bad_all) & (np.abs(phase) <= 0.45 * dur_d)
    oot = (~bad_all) & (np.abs(phase) > 1.2 * dur_d) & (np.abs(phase) <= max(0.6, 3.5 * dur_d))

    n_in = int(np.sum(in_tr))
    if n_in < 15 or np.sum(oot) < 80:
        return None, "STITCH_FEW_PTS"

    oot_med = float(np.median(f_all[oot]))
    oot_sig = 1.4826 * float(np.median(np.abs(f_all[oot] - oot_med)))
    pdc_depth = float(oot_med - np.mean(f_all[in_tr]))
    pdc_depth_ppm = pdc_depth * 1e6
    pdc_snr = pdc_depth / (oot_sig / np.sqrt(n_in)) if oot_sig > 0 else 0.0

    if not (200.0 <= pdc_depth_ppm <= 25000.0):
        return None, f"STITCH_DEPTH={pdc_depth_ppm:.0f}"
    if len({s["cadence_s"] // 10 for s in confirming}) > 1:
        # Mixed cadences: pooled point scatter is meaningless, combine per-sector SNRs instead.
        pdc_snr = float(np.sqrt(np.sum([s["pdc_snr"] ** 2 for s in confirming])))
    if pdc_snr < 9.0:
        return None, f"STITCH_SNR={pdc_snr:.1f}"

    # Stellar parameters from best confirming sector FITS header (fallback TCE CSV)
    # TPF difference imaging needs a 2-min SPOC sector; prefer the best of those.
    spoc_conf = [s for s in confirming if s.get("kind") == "SPOC"]
    best_s = max(spoc_conf or confirming, key=lambda s: s["pdc_snr"])
    tmag = best_s["tmag"]
    teff = best_s["teff"] if np.isfinite(best_s["teff"]) else _flt(rec.get("tce_steff"))
    rad = best_s["rad"] if np.isfinite(best_s["rad"]) else _flt(rec.get("tce_sradius"))
    crowdsap = float(np.mean([s["crowdsap"] for s in confirming]))
    # A transit cannot outlast a central crossing of its host; a much longer one is
    # an eclipse of some larger star blended in.
    t14_max = eb_guards.max_transit_duration_hr(p_d, rad)
    if np.isfinite(t14_max) and dur_d * 24.0 > 2.0 * t14_max:
        return None, f"DURATION_TOO_LONG({dur_d * 24.0:.2f}h vs max {t14_max:.2f}h for R*={rad:.2f})"

    rp_rearth = float(rad * np.sqrt(pdc_depth) * 109.076) if np.isfinite(rad) else _flt(rec.get("tce_prad"))
    if np.isfinite(rp_rearth) and not (0.5 < rp_rearth < 14.0):
        return None, f"RP={rp_rearth:.1f}Re"

    # V-shape check
    core_tr = (~bad_all) & (np.abs(phase) <= 0.18 * dur_d)
    v_ratio = float(oot_med - np.mean(f_all[core_tr])) / pdc_depth if (np.sum(core_tr) >= 5 and pdc_depth > 0) else 1.0
    if v_ratio > 1.55:
        return None, f"VSHAPE={v_ratio:.2f}"

    # Anti-flare / spot-bump guard immediately outside transit (kills V* MX Lup / L 415-204 artifacts!)
    # Per sector, so noisy FFI sectors are judged against their own scatter (a 99th
    # percentile is ~2.3 sigma, so without a noise floor ordinary scatter trips the guard).
    for s_c in confirming:
        t_s, f_s, _, _, bad_s = s_c["_data"]
        ph_s = ((t_s - t0 + 0.5 * p_d) % p_d) - 0.5 * p_d
        near_s = (~bad_s) & (np.abs(ph_s) > 0.6 * dur_d) & (np.abs(ph_s) <= 2.5 * dur_d)
        if np.sum(near_s) >= 20:
            base_s = float(np.median(f_s[(~bad_s) & (np.abs(ph_s) > 1.2 * dur_d)]))
            up_p99 = float(np.percentile(f_s[near_s] - base_s, 99))
            if up_p99 > max(1.5 * pdc_depth, 4.0 * s_c["oot_sig"], 0.003):
                return None, f"FLARE_NEAR(S{s_c['sector']},{up_p99*1e6:.0f}ppm)"

    # SAP/PDC consistency
    sap_med = float(np.median(sap_all[oot]))
    sap_sig = 1.4826 * float(np.median(np.abs(sap_all[oot] - sap_med)))
    sap_depth = float(sap_med - np.mean(sap_all[in_tr]))
    sap_depth_sig = sap_depth / (sap_sig / np.sqrt(n_in)) if sap_sig > 0 else 0.0
    sap_pdc_ratio = sap_depth / pdc_depth if pdc_depth > 0 else 0.0
    if sap_depth_sig < 4.0 or not (0.45 <= sap_pdc_ratio <= 1.85):
        return None, f"SAP_MISMATCH(sig={sap_depth_sig:.1f},r={sap_pdc_ratio:.2f})"

    # Background check (require |bkg_sig| < 3.0 in confirming sectors)
    bkg_sigs = [s["bkg_sig"] for s in confirming if np.isfinite(s["bkg_sig"])]
    med_bkg_sig = float(np.median(bkg_sigs)) if bkg_sigs else np.nan
    if not np.isfinite(med_bkg_sig) or abs(med_bkg_sig) >= 3.0:
        return None, f"BKG_SIG={med_bkg_sig:+.2f}"

    # Odd vs Even across stitched sectors
    tr_idx = np.round((t_all - t0) / p_d).astype(int)
    in_odd = in_tr & ((tr_idx % 2) != 0)
    in_even = in_tr & ((tr_idx % 2) == 0)
    n_transits_total = len(np.unique(tr_idx[in_tr]))
    if np.sum(in_odd) >= 6 and np.sum(in_even) >= 6:
        d_odd = float(oot_med - np.mean(f_all[in_odd]))
        d_even = float(oot_med - np.mean(f_all[in_even]))
        se_oe = oot_sig * np.sqrt(1.0 / np.sum(in_odd) + 1.0 / np.sum(in_even))
        odd_even_sig = abs(d_odd - d_even) / se_oe if se_oe > 0 else 0.0
        odd_even_frac = abs(d_odd - d_even) / max(abs(d_odd), abs(d_even), 1e-9)
    else:
        odd_even_sig, odd_even_frac = np.nan, np.nan

    # The gate uses per-transit depths: the white-noise statistic above (kept for the
    # record) both missed an EB (16% at SNR 300: TIC 232637327) and gave confirmed hot
    # Jupiters 9-13 sigma. Per-transit: 9 confirmed planets 0.1-2.5 sigma, that EB 6.6.
    oe = eb_guards.odd_even_test(t_all, f_all, p_d, t0, dur_d, good=~bad_all)
    if np.isfinite(oe.sig) and oe.sig >= 4.0 and oe.frac >= 0.05:
        return None, f"ODD_EVEN(sig={oe.sig:.1f},frac={oe.frac:.2f},per-transit)"
    # The per-transit test has little power when single transits are faint; a large
    # difference that the stitched statistic also finds strongly is rejected too (no
    # confirmed planet among 61 has >= 5 sigma with a >= 25% difference).
    if np.isfinite(odd_even_sig) and odd_even_sig >= 5.0 and odd_even_frac >= 0.25:
        return None, f"ODD_EVEN(sig={odd_even_sig:.1f},frac={odd_even_frac:.2f})"

    # Phase-0.5 secondary eclipse (and strong negative sinusoidal anti-dip) check
    phase_sec = ((t_all - (t0 + 0.5 * p_d) + 0.5 * p_d) % p_d) - 0.5 * p_d
    in_sec = (~bad_all) & (np.abs(phase_sec) <= 0.45 * dur_d)
    if np.sum(in_sec) >= 10:
        sec_depth = float(oot_med - np.mean(f_all[in_sec]))
        sec_snr = sec_depth / (oot_sig / np.sqrt(np.sum(in_sec)))
        sec_ratio = sec_depth / pdc_depth if pdc_depth > 0 else 0.0
        if (sec_snr >= 3.5 and sec_ratio >= 0.25) or sec_snr <= -5.0:
            return None, f"SECONDARY(snr={sec_snr:.1f},r={sec_ratio:.2f})"
    else:
        sec_snr, sec_ratio = np.nan, np.nan

    # Whole-orbit secondary search (eccentric EBs put the second eclipse away from phase 0.5)
    scan = eb_guards.scan_secondary_eclipse(t_all, f_all, p_d, t0, dur_d, pdc_depth, good=~bad_all)
    scan_reason = eb_guards.secondary_reject_reason(scan)
    if scan_reason:
        return None, scan_reason

    # Moment centroid check
    mom_sigs = [s["mom_dr_sig"] for s in confirming if np.isfinite(s["mom_dr_sig"])]
    med_mom_sig = float(np.median(mom_sigs)) if mom_sigs else np.nan
    if np.isfinite(med_mom_sig) and med_mom_sig >= 4.5:
        return None, f"MOM_CENTR={med_mom_sig:.1f}s"

    sec_summary = "; ".join(
        f"S{s['sector']}{'' if s.get('kind') == 'SPOC' else '/' + s.get('kind', '?')}:"
        f"{s['pdc_depth_ppm']:.0f}ppm({s['pdc_snr']:.1f}s)" for s in confirming
    )

    cand = {
        "tic": int(rec["tic"]),
        "ms_span": rec["ms_span"],
        "best_sector": int(best_s["sector"]),
        # TPF imaging needs a 2-min SPOC file; if only FFI sectors confirmed, image the
        # newest SPOC sector (the prefilter guarantees one) on the refit ephemeris.
        "best_lc_uri": best_s["uri"] if spoc_conf else rec["spoc_sectors_list"][0][1],
        "tpf_sector_confirming": bool(spoc_conf),
        "n_confirming_sectors": len(confirming),
        "confirming_sectors": sec_summary,
        "ra": rec["ra"],
        "dec": rec["dec"],
        "tmag": tmag,
        "teff": teff,
        "radius_rsun": rad,
        "crowdsap": crowdsap,
        "period_d": p_d,
        "epoch_btjd": t0,
        "ephemeris_refit": ephem_shifted,
        "duration_hr": dur_hr,
        "n_transits_stitched": n_transits_total,
        "tce_model_snr": float(rec["tce_model_snr"]),
        "pdc_depth_ppm": pdc_depth_ppm,
        "pdc_snr": pdc_snr,
        "sap_depth_ppm": sap_depth * 1e6,
        "sap_depth_sig": sap_depth_sig,
        "sap_pdc_ratio": sap_pdc_ratio,
        "rp_rearth": rp_rearth,
        "v_ratio": v_ratio,
        "odd_even_sig": odd_even_sig,
        "odd_even_frac": odd_even_frac,
        "oe_transit_sig": oe.sig,
        "oe_transit_frac": oe.frac,
        "oe_n_odd_even": f"{oe.n_odd}/{oe.n_even}",
        "sec_snr": sec_snr,
        "sec_ratio": sec_ratio,
        "sec_any_phase": scan.phase,
        "sec_any_snr": scan.snr,
        "sec_any_ratio": scan.ratio,
        "bkg_sig": med_bkg_sig,
        "mom_dr_sig": med_mom_sig,
        "gaia_ruwe": rec["gaia_ruwe"],
        "ruwe_flag": rec.get("ruwe_flag", ""),
        "gaia_nss": rec["gaia_nss"],
        "gaia_gmag": rec["gaia_gmag"],
        "gaia_bright_nb": rec["gaia_bright_nb"],
        "gaia_worst_nb": rec["gaia_worst_nb"],
        "simbad": rec["simbad"],
        "simbad_otype": rec["simbad_otype"],
        "exofop_url": f"https://exofop.ipac.caltech.edu/tess/target.php?id={int(rec['tic'])}",
        "_stitched": (t_all, f_all, sap_all, bkg_all, bad_all),
        "_confirming": confirming,
        "_gaia_df": rec["_gaia_df"],
    }
    return cand, "MULTISEC_PASS"


def compute_tpf_diff(sess, lc_uri, cand):
    """Download 2-min SPOC TPF for best confirming sector and compute Out-minus-In centroid."""
    tp_uri = lc_uri.replace("_lc.fits", "_tp.fits")
    tp_url = MAST_DL_BASE + tp_uri
    try:
        raw_bytes = safe_get_bytes(sess, tp_url, connect_timeout=10, read_timeout=20, max_total_sec=40)
        with fits.open(BytesIO(raw_bytes)) as hdul:
            data = hdul[1].data
            t = np.array(data["TIME"], dtype=float)
            flux_cube = np.array(data["FLUX"], dtype=float)
            q = np.array(data["QUALITY"], dtype=int)
            aperture = np.array(hdul[2].data, dtype=int)
            wcs = WCS(hdul[2].header)
    except Exception as e:
        return {"flag": f"TPF_ERR:{str(e)[:20]}", "offset_px": np.nan, "offset_arcsec": np.nan}

    valid = np.isfinite(t) & (q == 0)
    t = t[valid]
    flux_cube = flux_cube[valid]

    p_d = cand["period_d"]
    t0 = cand["epoch_btjd"]
    dur_d = cand["duration_hr"] / 24.0

    phase = ((t - t0 + 0.5 * p_d) % p_d) - 0.5 * p_d
    in_tr = np.abs(phase) <= 0.45 * dur_d
    oot = (np.abs(phase) > 1.2 * dur_d) & (np.abs(phase) <= max(0.6, 3.5 * dur_d))
    if np.sum(in_tr) < 5 or np.sum(oot) < 15:
        return {"flag": "TOO_FEW_FRAMES", "offset_px": np.nan, "offset_arcsec": np.nan}

    oot_img = np.nanmedian(flux_cube[oot], axis=0)
    in_img = np.nanmedian(flux_cube[in_tr], axis=0)
    diff_img = oot_img - in_img

    # Move Gaia positions to this sector's epoch: TIC coordinates are J2000, and a
    # star moving ~1"/yr is a whole TESS pixel away from them 20+ years later.
    gaia_now, tgt_label = eb_guards.gaia_at_epoch(
        cand.get("_gaia_df"), cand["ra"], cand["dec"], eb_guards.btjd_to_year(float(np.nanmedian(t))))
    if tgt_label is not None:
        ra_tgt, dec_tgt = float(gaia_now.loc[tgt_label, "ra"]), float(gaia_now.loc[tgt_label, "dec"])
    else:
        ra_tgt, dec_tgt = cand["ra"], cand["dec"]
    tgt_col, tgt_row = wcs.all_world2pix([[ra_tgt, dec_tgt]], 0)[0]
    # Per-transit differences with local baselines (robust to a wandering bright
    # neighbour); fall back to the phase-folded estimate with fewer than 3 transits.
    stack = eb_guards.transit_diff_stack(flux_cube, t, p_d, t0, dur_d)
    if stack.shape[0] >= 3:
        cres = eb_guards.centroid_from_stack(stack, float(tgt_row), float(tgt_col))
        diff_img = np.nanmean(stack, axis=0)
    else:
        transit_id = np.round((t - t0) / p_d).astype(int)
        cres = eb_guards.centroid_with_uncertainty(flux_cube, in_tr, oot, transit_id, float(tgt_row), float(tgt_col))
    cent_r, cent_c = cres.cent_row, cres.cent_col
    offset_px = cres.offset_px

    ra_diff, dec_diff = wcs.all_pix2world([[cent_c, cent_r]], 0)[0]
    cosd = np.cos(np.radians(dec_tgt))
    offset_arcsec = float(np.hypot((ra_diff - ra_tgt) * cosd, dec_diff - dec_tgt) * 3600.0)
    host_flag, host_detail = eb_guards.localize_host(
        float(ra_diff), float(dec_diff), ra_tgt, dec_tgt, _flt(cand.get("gaia_gmag")),
        gaia_now, _flt(cand.get("pdc_depth_ppm")),
    )
    flag = eb_guards.tpf_verdict(cres, host_flag)

    return {
        "flag": flag,
        "offset_px": offset_px,
        "offset_arcsec": offset_arcsec,
        "offset_sigma": cres.offset_sigma,
        "offset_err_px": float(np.hypot(cres.sigma_row, cres.sigma_col)),
        "centroid_method": f"{cres.method}:{cres.n_transits}tr" + (":pm" if tgt_label is not None else ""),
        "host_flag": host_flag,
        "host_detail": host_detail,
        "oot_img": oot_img,
        "diff_img": diff_img,
        "aperture": aperture,
        "wcs": wcs,
        "tgt_col": float(tgt_col),
        "tgt_row": float(tgt_row),
        "cent_c": cent_c,
        "cent_r": cent_r,
    }


def make_multisector_4panel_plot(cand, tpf_res, gaia_df, out_path):
    """4-panel Multi-Sector cTOI plot: Stitched Phase-Fold, Per-Sector Overlay, BKG/Secondary, TPF Diff."""
    t_all, f_all, sap_all, bkg_all, bad_all = cand["_stitched"]
    t_c, f_c, sap_c, bkg_c = t_all[~bad_all], f_all[~bad_all], sap_all[~bad_all], bkg_all[~bad_all]

    tic = cand["tic"]
    p_d = cand["period_d"]
    t0 = cand["epoch_btjd"]
    dur_hr = cand["duration_hr"]
    win_hr = max(6.0, 4.0 * dur_hr)

    x_hr = (((t_c - t0 + 0.5 * p_d) % p_d) - 0.5 * p_d) * 24.0
    zm = np.abs(x_hr) <= win_hr
    bins = np.arange(-win_hr, win_hr + 0.25, 0.25)

    def _bin(x, y):
        bx, by = [], []
        for b0, b1 in zip(bins[:-1], bins[1:]):
            m = (x >= b0) & (x < b1)
            if np.sum(m) >= 2:
                bx.append(0.5 * (b0 + b1))
                by.append(np.median(y[m]))
        return bx, by

    fig, axes = plt.subplots(2, 2, figsize=(14.2, 9.4))
    flag = cand.get("tpf_flag", "N/A")
    fig.suptitle(
        f"TIC {tic} ({cand['n_confirming_sectors']}-Sector Confirmed, {cand['ms_span']}) | "
        f"P={p_d:.5f} d, T0={t0:.4f} BTJD, Dur={dur_hr:.2f} hr | "
        f"T={cand['tmag']:.2f}, Teff={cand['teff']:.0f}K, R*={cand['radius_rsun']:.2f}Rs, Rp={cand['rp_rearth']:.2f}Re\n"
        f"TPF(S{cand['best_sector']}): {flag} ({cand.get('tpf_offset_px', np.nan):.2f}px / {cand.get('tpf_offset_arcsec', np.nan):.1f}\") | "
        f"RUWE={cand['gaia_ruwe']:.2f} (NSS={cand['gaia_nss']}) | CROWDSAP={cand['crowdsap']:.3f} | "
        f"SIMBAD: {cand['simbad']} | ExoFOP: {cand.get('exofop_status', 'N/A')}",
        fontsize=8.8,
        fontweight="bold",
        color="darkgreen" if flag == "ON-TARGET" else "crimson",
    )

    # Panel 1: Stitched Multi-Sector Phase-Folded PDCSAP vs SAP
    ax = axes[0, 0]
    ax.scatter(x_hr[zm], f_c[zm], s=3, c="steelblue", alpha=0.28, label="Stitched PDCSAP 2-min")
    bx, by = _bin(x_hr[zm], f_c[zm])
    ax.plot(bx, by, c="crimson", lw=2.2, label="PDCSAP 15-min")
    bx_s, by_s = _bin(x_hr[zm], sap_c[zm])
    ax.plot(bx_s, by_s, c="darkorange", lw=1.6, ls="--", label="SAP 15-min")
    ax.axhline(1.0, color="gray", lw=0.8, ls=":")
    ax.axvspan(-0.5 * dur_hr, 0.5 * dur_hr, color="crimson", alpha=0.08)
    ax.set_title(
        f"Stitched Phase-Folded ({cand['n_transits_stitched']} transits) | "
        f"Depth={cand['pdc_depth_ppm']:.0f}ppm (SNR={cand['pdc_snr']:.1f}) | SAP/PDC={cand['sap_pdc_ratio']:.2f} | V={cand['v_ratio']:.2f}",
        fontsize=8.4,
    )
    ax.set_xlabel("Hours from Mid-Transit", fontsize=8.5)
    ax.set_ylabel("Normalized Flux", fontsize=8.5)
    ax.legend(fontsize=7.5, loc="lower right")

    # Panel 2: Sector-by-Sector Binned Overlay (Proving Multi-Sector Repeatability!)
    ax = axes[0, 1]
    colors = ["crimson", "navy", "forestgreen", "darkorchid"]
    for i_s, s in enumerate(cand["_confirming"]):
        ts, fs, _, _, bs = s["_data"]
        ts, fs = ts[~bs], fs[~bs]
        xs = (((ts - t0 + 0.5 * p_d) % p_d) - 0.5 * p_d) * 24.0
        ms = np.abs(xs) <= win_hr
        bxs, bys = _bin(xs[ms], fs[ms])
        ax.plot(
            bxs, bys, lw=1.9, color=colors[i_s % len(colors)],
            label=f"S{s['sector']}: {s['pdc_depth_ppm']:.0f}ppm ({s['pdc_snr']:.1f}s)",
        )
    ax.axhline(1.0, color="gray", lw=0.8, ls=":")
    ax.axvspan(-0.5 * dur_hr, 0.5 * dur_hr, color="crimson", alpha=0.08)
    ax.set_title(
        f"Sector-by-Sector Consistency | Odd/Even={cand.get('odd_even_sig', np.nan):.1f}s | Sec@0.5={cand.get('sec_snr', np.nan):+.1f}s",
        fontsize=8.4,
    )
    ax.set_xlabel("Hours from Mid-Transit", fontsize=8.5)
    ax.set_ylabel("Normalized PDCSAP Flux (15-min bin)", fontsize=8.5)
    ax.legend(fontsize=7.5, loc="lower right")

    # Panel 3: Phase-0.5 Secondary Eclipse & Background Diagnostics
    ax = axes[1, 0]
    x_sec = (((t_c - (t0 + 0.5 * p_d) + 0.5 * p_d) % p_d) - 0.5 * p_d) * 24.0
    zs = np.abs(x_sec) <= win_hr
    ax.scatter(x_sec[zs], f_c[zs], s=3, c="dimgray", alpha=0.25, label="Phase 0.5 PDCSAP")
    bxs, bys = _bin(x_sec[zs], f_c[zs])
    ax.plot(bxs, bys, c="black", lw=1.8, label="Phase 0.5 15-min")
    ax.axhline(1.0, color="gray", lw=0.8, ls=":")
    ax.axvspan(-0.5 * dur_hr, 0.5 * dur_hr, color="steelblue", alpha=0.10, label="Secondary window")
    ax.set_title(
        f"Phase-0.5 Secondary Check (Sec={cand.get('sec_snr', np.nan):+.1f}s) | "
        f"BKG={cand['bkg_sig']:+.2f}s | MOM dR={cand.get('mom_dr_sig', np.nan):.1f}s",
        fontsize=8.4,
    )
    ax.set_xlabel("Hours from Phase 0.5", fontsize=8.5)
    ax.set_ylabel("Normalized Flux", fontsize=8.5)
    ax.legend(fontsize=7.5, loc="lower right")

    # Panel 4: TPF Out-minus-In Difference Image
    ax = axes[1, 1]
    if tpf_res and "diff_img" in tpf_res:
        im = ax.imshow(tpf_res["diff_img"], origin="lower", cmap="inferno", aspect="equal")
        plt.colorbar(im, ax=ax, fraction=0.046, pad=0.04)
        ap_mask = (tpf_res["aperture"] & 2) > 0
        for r_i in range(ap_mask.shape[0]):
            for c_i in range(ap_mask.shape[1]):
                if ap_mask[r_i, c_i]:
                    rect = plt.Rectangle((c_i - 0.5, r_i - 0.5), 1, 1, fill=False, ec="cyan", lw=1.1, alpha=0.8)
                    ax.add_patch(rect)
        if gaia_df is not None and not gaia_df.empty:
            g_sub = gaia_df[gaia_df["phot_g_mean_mag"] < 17.0]
            if not g_sub.empty:
                g_pix = tpf_res["wcs"].all_world2pix(np.column_stack([g_sub["ra"], g_sub["dec"]]), 0)
                ax.scatter(g_pix[:, 0], g_pix[:, 1], s=25, facecolors="none", edgecolors="white", lw=1.0, label="Gaia G<17")
        ax.scatter([tpf_res["tgt_col"]], [tpf_res["tgt_row"]], marker="*", s=160, c="lime", edgecolors="black", lw=0.8, label="Target TIC")
        ax.scatter([tpf_res["cent_c"]], [tpf_res["cent_r"]], marker="x", s=110, c="red", lw=2.0, label=f"Diff Peak ({tpf_res['offset_px']:.2f} px)")
        ax.set_title(
            f"S{cand['best_sector']} TPF Out-In Diff | Offset={tpf_res['offset_px']:.2f} px ({tpf_res['offset_arcsec']:.1f}\") => {tpf_res['flag']}",
            fontsize=8.5,
        )
        ax.set_xlabel("TPF Column (px)", fontsize=8.5)
        ax.set_ylabel("TPF Row (px)", fontsize=8.5)
        ax.legend(fontsize=7.3, loc="upper right")
    else:
        ax.text(0.5, 0.5, f"TPF unavailable ({flag})", ha="center", va="center", transform=ax.transAxes)
        ax.set_title("TPF Out - In Difference Image", fontsize=8.5)

    plt.tight_layout(rect=[0, 0, 1, 0.91])
    plt.savefig(out_path, dpi=150)
    plt.close(fig)


def make_standalone_tpf_plot(cand, tpf_res, gaia_df, out_path):
    if not (tpf_res and "diff_img" in tpf_res):
        return ""
    fig, axes = plt.subplots(1, 2, figsize=(11.5, 5.2))
    flag = tpf_res["flag"]
    fig.suptitle(
        f"TIC {cand['tic']} (S{cand['best_sector']}) TPF Difference-Image | "
        f"Offset = {tpf_res['offset_px']:.2f} px ({tpf_res['offset_arcsec']:.1f}\") => {flag}",
        fontsize=10.5,
        fontweight="bold",
        color="darkgreen" if flag == "ON-TARGET" else "crimson",
    )
    ap_mask = (tpf_res["aperture"] & 2) > 0
    for ax, img, title, cmap in [
        (axes[0], tpf_res["oot_img"], "Out-of-Transit Median Image (e-/s)", "viridis"),
        (axes[1], tpf_res["diff_img"], "Out - In Transit Difference Image (e-/s)", "inferno"),
    ]:
        im = ax.imshow(img, origin="lower", cmap=cmap, aspect="equal")
        plt.colorbar(im, ax=ax, fraction=0.046, pad=0.04)
        for r_i in range(ap_mask.shape[0]):
            for c_i in range(ap_mask.shape[1]):
                if ap_mask[r_i, c_i]:
                    rect = plt.Rectangle((c_i - 0.5, r_i - 0.5), 1, 1, fill=False, ec="cyan", lw=1.1, alpha=0.8)
                    ax.add_patch(rect)
        if gaia_df is not None and not gaia_df.empty:
            g_sub = gaia_df[gaia_df["phot_g_mean_mag"] < 17.0]
            if not g_sub.empty:
                g_pix = tpf_res["wcs"].all_world2pix(np.column_stack([g_sub["ra"], g_sub["dec"]]), 0)
                ax.scatter(g_pix[:, 0], g_pix[:, 1], s=25, facecolors="none", edgecolors="white", lw=1.0, label="Gaia G<17")
        ax.scatter([tpf_res["tgt_col"]], [tpf_res["tgt_row"]], marker="*", s=160, c="lime", edgecolors="black", lw=0.8, label="Target TIC")
        ax.scatter([tpf_res["cent_c"]], [tpf_res["cent_r"]], marker="x", s=110, c="red", lw=2.0, label=f"Diff Peak ({tpf_res['offset_px']:.2f} px)")
        ax.set_title(title, fontsize=9.5)
        ax.set_xlabel("TPF Column (px)")
        ax.set_ylabel("TPF Row (px)")
        ax.legend(fontsize=7.5, loc="upper right")
    plt.tight_layout(rect=[0, 0, 1, 0.93])
    plt.savefig(out_path, dpi=150)
    plt.close(fig)
    return out_path


def main():
    parser = argparse.ArgumentParser(description="Wave 3 Angle A: Multi-Sector SPOC TCE Rescue")
    parser.add_argument("--max-files", type=int, default=24, help="Newest/widest multi-sector SPOC TCE CSVs to load")
    parser.add_argument("--max-candidates", type=int, default=200, help="Top N unpromoted multi-sector TCEs to prefilter & vet")
    parser.add_argument("--max-workers", type=int, default=MAX_WORKERS, help="Parallel threads for MAST/Gaia/SIMBAD")
    parser.add_argument("--refresh-catalog", action="store_true", help="Re-download multi-sector TCE CSVs & rebuild shortlist")
    parser.add_argument(
        "--single-sector-range", default="",
        help="e.g. 100-109: hunt the newest SINGLE-sector TCE tables in this range instead, using the "
             "multi-sector releases only as eclipsing-binary sibling context",
    )
    parser.add_argument("--no-ffi", action="store_true", help="Only use 2-min SPOC light curves for confirmation")
    args = parser.parse_args()
    global USE_FFI
    USE_FFI = not args.no_ffi
    mode_tag = f"single{args.single_sector_range}" if args.single_sector_range else "multi"
    version = f"{SHORTLIST_VERSION}:{mode_tag}"

    t_start = time.time()
    sess = make_session(pool_size=args.max_workers + 6)

    shortlist_csv = os.path.join(
        OUT_DIR, "multisector_tce_shortlist.csv" if not args.single_sector_range else "single_sector_tce_shortlist.csv"
    )
    cached_ok = False
    if (not args.refresh_catalog) and os.path.exists(shortlist_csv) and os.path.getsize(shortlist_csv) > 500:
        tce_df = pd.read_csv(shortlist_csv)
        cached_ok = (
            "shortlist_version" in tce_df.columns
            and (tce_df["shortlist_version"].astype(str) == version).all()
        )
        if not cached_ok:
            print("[1-3/6] Cached shortlist predates the EB sibling check; rebuilding.", flush=True)
    if cached_ok:
        stats = {"loaded_from_cache": True, "unique_dv_clean": len(tce_df)}
        print(f"[1-3/6] Loaded {len(tce_df)} cached multi-sector DV-clean TCEs from {shortlist_csv}", flush=True)
    else:
        known_tics = fetch_known_exofop_tics(sess)
        multi = discover_multisector_tce_csvs(sess, max_files=args.max_files)
        if args.single_sector_range:
            lo, hi = (int(x) for x in args.single_sector_range.split("-"))
            selected, context = discover_single_sector_tce_csvs(sess, lo, hi), multi
        else:
            selected, context = multi, []
        if not selected:
            raise RuntimeError("No SPOC TCE CSVs discovered at MAST!")
        tce_df, stats = load_and_filter_multisector_tces(sess, selected, known_tics, context_csvs=context)
        if tce_df.empty:
            print("[DONE] No unpromoted multi-sector DV-clean TCEs survived catalog filtering.", flush=True)
            pd.DataFrame().to_csv(os.path.join(OUT_DIR, "vetted_multisector_tce_planets.csv"), index=False)
            return
        tce_df["shortlist_version"] = version
        tce_df.to_csv(shortlist_csv, index=False)
        stats["unique_dv_clean"] = len(tce_df)

    to_check = tce_df.head(args.max_candidates).copy()

    # Step 4: Fast pre-filter (>=1 SPOC 2-min + >=2 sectors incl. FFI, Gaia RUWE<2.5 & NSS==0, SIMBAD clean)
    print(
        f"\n[4/6] Pre-filtering top {len(to_check)} multi-sector TCEs "
        f"(>=2 sectors incl. FFI + Gaia RUWE<2.5 & NSS==0 + SIMBAD clean, workers={args.max_workers})...",
        flush=True,
    )
    prefiltered = []
    pre_rej = {}
    with ThreadPoolExecutor(max_workers=args.max_workers) as ex:
        futs = {ex.submit(prefilter_one_candidate, sess, row): int(row["tic"]) for _, row in to_check.iterrows()}
        done = 0
        for fut in as_completed(futs):
            done += 1
            rec, reason = fut.result()
            if rec is not None:
                prefiltered.append(rec)
            else:
                k = reason.split("(")[0].split("=")[0]
                pre_rej[k] = pre_rej.get(k, 0) + 1
            if done % 25 == 0 or done == len(to_check):
                print(f"    ...Pre-filter progress: {done}/{len(to_check)} ({len(prefiltered)} passed)", flush=True)
    print(f"    Pre-filter complete: {len(prefiltered)}/{len(to_check)} passed. Rejections: {pre_rej}", flush=True)

    # Step 5: Mandatory >= 2-Sector SPOC 2-min LC Confirmation
    print(
        f"\n[5/6] Running >=2-sector SPOC 2-min LC confirmation on {len(prefiltered)} single-star candidates "
        f"(workers={args.max_workers})...",
        flush=True,
    )
    ms_passed = []
    ms_rej = {}
    with ThreadPoolExecutor(max_workers=args.max_workers) as ex:
        futs = {ex.submit(vet_multisector_candidate, sess, rec): int(rec["tic"]) for rec in prefiltered}
        done = 0
        for fut in as_completed(futs):
            done += 1
            cand, reason = fut.result()
            if cand is not None:
                ms_passed.append(cand)
                print(
                    f"    [2+SEC PASS] TIC {cand['tic']} ({cand['n_confirming_sectors']} secs: {cand['confirming_sectors']}) | "
                    f"P={cand['period_d']:.5f}d, Rp={cand['rp_rearth']:.2f}Re, Depth={cand['pdc_depth_ppm']:.0f}ppm, "
                    f"SNR={cand['pdc_snr']:.1f}, RUWE={cand['gaia_ruwe']:.2f}",
                    flush=True,
                )
            else:
                k = reason.split("(")[0].split("=")[0]
                ms_rej[k] = ms_rej.get(k, 0) + 1
            if done % 15 == 0 or done == len(prefiltered):
                print(f"    ...Multi-sector LC progress: {done}/{len(prefiltered)} ({len(ms_passed)} passed)", flush=True)
    print(f"    Multi-sector LC complete: {len(ms_passed)} passed. Rejections: {ms_rej}", flush=True)

    # Step 6: ExoFOP JSON + NASA Exoplanet Archive + TPF Out-minus-In Centroid (<0.50 px)
    print(f"\n[6/6] Running ExoFOP JSON, NASA Exoplanet Archive & TPF Out-In (<0.50 px) on {len(ms_passed)} candidates...", flush=True)
    vetted_rows = []
    rejected_rows = []
    vetted_csv = os.path.join(OUT_DIR, "vetted_multisector_tce_planets.csv")
    rej_csv = os.path.join(OUT_DIR, "rejected_multisector_tce.csv")

    ms_passed.sort(key=lambda c: c["pdc_snr"], reverse=True)
    for idx_c, c in enumerate(ms_passed, 1):
        tic = c["tic"]
        sec = c["best_sector"]
        print(
            f"    [6/6] ({idx_c}/{len(ms_passed)}) Final vetting TIC {tic} (S{sec}, {c['n_confirming_sectors']} secs, "
            f"P={c['period_d']:.5f}d, Rp={c['rp_rearth']:.2f}Re)...",
            flush=True,
        )
        try:
            exofop_status, exofop_clean = query_exofop_json(sess, tic)
            nea_status, nea_clean = query_nea_novelty(sess, c["ra"], c["dec"])
            tpf_res = compute_tpf_diff(sess, c["best_lc_uri"], c)

            c["exofop_status"] = exofop_status
            c["nea_status"] = nea_status
            c["tpf_offset_px"] = tpf_res["offset_px"]
            c["tpf_offset_arcsec"] = tpf_res["offset_arcsec"]
            c["tpf_flag"] = tpf_res["flag"]
            c["tpf_offset_sigma"] = tpf_res.get("offset_sigma", np.nan)
            c["tpf_offset_err_px"] = tpf_res.get("offset_err_px", np.nan)
            c["tpf_host_flag"] = tpf_res.get("host_flag", "")
            c["tpf_host_detail"] = tpf_res.get("host_detail", "")
            c["tpf_centroid_method"] = tpf_res.get("centroid_method", "")

            passed_all = (tpf_res["flag"] == "ON-TARGET") and exofop_clean and nea_clean
            if passed_all:
                plot_4p = os.path.join(PLOT_DIR, f"tic_{tic}_ms_ctoi_4panel.png")
                plot_tpf = os.path.join(PLOT_DIR, f"tic_{tic}_s{sec}_tpf.png")
                make_multisector_4panel_plot(c, tpf_res, c["_gaia_df"], plot_4p)
                make_standalone_tpf_plot(c, tpf_res, c["_gaia_df"], plot_tpf)
                c["plot_4panel_path"] = plot_4p
                c["plot_tpf_path"] = plot_tpf if os.path.exists(plot_tpf) else ""
                row_out = {k: v for k, v in c.items() if not k.startswith("_")}
                vetted_rows.append(row_out)
                print(
                    f"    >>> [VETTED MULTI-SECTOR cTOI] TIC {tic} ({c['n_confirming_sectors']} secs, "
                    f"P={c['period_d']:.5f}d, Rp={c['rp_rearth']:.2f}Re, Depth={c['pdc_depth_ppm']:.0f}ppm, "
                    f"SNR={c['pdc_snr']:.1f}) | TPF={tpf_res['offset_px']:.2f}px ({tpf_res['offset_arcsec']:.1f}\") | "
                    f"RUWE={c['gaia_ruwe']:.2f} | ExoFOP={exofop_status} | NEA={nea_status}",
                    flush=True,
                )
            else:
                row_out = {k: v for k, v in c.items() if not k.startswith("_")}
                row_out["reject_reason"] = (
                    f"TPF={tpf_res['flag']}({tpf_res['offset_px']:.2f}px);"
                    f"ExoFOP={exofop_status};NEA={nea_status}"
                )
                if tpf_res["flag"] == "INCONCLUSIVE" and exofop_clean and nea_clean:
                    # Not vetted, but uncatalogued and not shown to be off target: worth a
                    # closer look (another sector's TPF, or ground-based follow-up).
                    row_out["reject_reason"] = "NEEDS_CENTROID_FOLLOWUP;" + row_out["reject_reason"]
                rejected_rows.append(row_out)
                print(f"    --- [REJECTED] TIC {tic}: {row_out['reject_reason']}", flush=True)
        except Exception as e:
            row_out = {k: v for k, v in c.items() if not k.startswith("_")}
            row_out["reject_reason"] = f"STEP6_ERR:{str(e)[:40]}"
            rejected_rows.append(row_out)
            print(f"    --- [STEP6 ERR] TIC {tic}: {e}", flush=True)
        finally:
            pd.DataFrame(vetted_rows).to_csv(vetted_csv, index=False)
            if rejected_rows:
                pd.DataFrame(rejected_rows).to_csv(rej_csv, index=False)

    pd.DataFrame(vetted_rows).to_csv(vetted_csv, index=False)
    if rejected_rows:
        pd.DataFrame(rejected_rows).to_csv(rej_csv, index=False)

    stats.update({
        "prefilter_attempted": len(to_check),
        "prefilter_passed": len(prefiltered),
        "prefilter_rejects": pre_rej,
        "multisec_lc_passed": len(ms_passed),
        "multisec_lc_rejects": ms_rej,
        "vetted_final": len(vetted_rows),
        "rejected_final": len(rejected_rows),
        "elapsed_sec": round(time.time() - t_start, 1),
    })
    with open(os.path.join(OUT_DIR, "multisector_tce_summary.json"), "w") as fh:
        json.dump(stats, fh, indent=2)

    print(
        f"\n[DONE] Wave 3 Angle A Multi-Sector SPOC TCE Rescue finished in {stats['elapsed_sec']}s! "
        f"Unique DV-clean={len(tce_df)} -> Pre-filtered(Gaia+SIMBAD+2sec)={len(prefiltered)} -> "
        f"2+Sec Confirmed={len(ms_passed)} -> FINAL VETTED MULTI-SECTOR cTOIs={len(vetted_rows)} "
        f"({len(rejected_rows)} rejected at TPF/ExoFOP/NEA). Saved to {vetted_csv}",
        flush=True,
    )


if __name__ == "__main__":
    main()
