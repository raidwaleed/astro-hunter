#!/usr/bin/env python3
"""
Wave 3 — Angle C: Known-TOI Coplanar Sibling Planet Hunt
=========================================================
Searches bright, clean, single-TOI hosts (CP/KP/PC, Tmag < 11.5, R* < 1.3 Rsun,
excluding multi-TOI TICs and known cTOIs) across >= 2 TESS 2-min SPOC sectors
for uncatalogued coplanar sibling transiting planets.

Pipeline:
  1. Download ExoFOP TOI & cTOI tables; select bright single-TOI hosts with >=2 sectors.
  2. Query MAST CAOM API for SPOC 2-min LCs (up to 6 most recent sectors per star,
     max_workers=8, strict 25s socket timeout + streaming deadlines).
  3. Mask out all known TOI transits (+/- 1.5 * duration around T0 + n*P), detrend
     each sector cleanly (2-pass 0.8-day rolling median), and stitch multi-sector residuals.
  4. Run multi-sector BLS (P = 0.5 - 30 d, SNR >= 8.5), rejecting harmonics of P_toi.
  5. Hardened multi-sector vetting:
       - >= 2 independent SPOC sectors confirming transit (SNR_sec >= 4.0)
       - 0.5 <= Rp < 14.0 Re
       - CROWDSAP > 0.80, |bkg_sig| < 3.0, SAP/PDC consistency (0.5 - 2.0)
       - Odd/Even < 3.0 sigma, Secondary@0.5 < 3.0 sigma
       - Gaia DR3 single-star gate: RUWE < 1.25 AND non_single_star == 0
       - Harvard SIMBAD EB/SB/TT* exclusion (allows Pl since host is a known TOI!)
       - Inline TPF Out-minus-In centroid shift < 0.50 px
  6. Save vetted_toi_siblings.csv incrementally + 4-panel PNGs in plots/.
"""

import argparse
import io
import json
import math
import os
import socket
import sys
import threading
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

socket.setdefaulttimeout(25)
os.environ.setdefault("MPLCONFIGDIR", "/tmp/mpl_wave3_sib_cache")

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import requests
from astropy.io import fits
from astropy.timeseries import BoxLeastSquares
from scipy.ndimage import binary_dilation, median_filter

# ---------------------------------------------------------------------------
# Configuration
# ---------------------------------------------------------------------------
OUT_DIR = Path(__file__).resolve().parent
_REPO_ROOT = str(OUT_DIR.parents[1])
if _REPO_ROOT not in sys.path:
    sys.path.insert(0, _REPO_ROOT)
from discovery_pipeline.common import eb_guards  # noqa: E402
PLOTS_DIR = OUT_DIR / "plots"
PLOTS_DIR.mkdir(parents=True, exist_ok=True)

TMAG_MAX = 11.5
RSTAR_MAX = 1.3
MAX_SECTORS_PER_STAR = 6
MIN_SECTORS_PER_STAR = 2
MAX_WORKERS = 8

# BLS & Vetting Thresholds
P_MIN_D = 0.5
P_MAX_D = 30.0
SNR_MIN = 8.5
DEPTH_MIN = 0.00020          # 200 ppm
DEPTH_MAX = 0.030            # 30,000 ppm
RP_MIN_RE = 0.5
RP_MAX_RE = 14.0
CROWDSAP_MIN = 0.80
BKG_SIG_MAX = 3.0
ODD_EVEN_MAX_SIG = 3.0
SECONDARY_MAX_SIG = 3.0
SEC_CONF_SNR_MIN = 4.0
MIN_CONF_SECTORS = 2
GAIA_RUWE_MAX = 1.25
TPF_CENTROID_MAX_PX = 0.50
GAP_THRESH_DAYS = 0.25

EXOFOP_TOI_CACHE = Path("/Users/a2251/.gemini/antigravity/scratch/astro-hunter/qlp_exoplanet_hunt/data/cache/exofop_toi.csv")
EXOFOP_CTOI_CACHE = Path("/Users/a2251/.gemini/antigravity/scratch/astro-hunter/qlp_exoplanet_hunt/data/cache/exofop_ctoi.csv")
EXOFOP_TOI_URL = "https://exofop.ipac.caltech.edu/tess/download_toi.php?sort=id&output=csv"
EXOFOP_CTOI_URL = "https://exofop.ipac.caltech.edu/tess/download_ctoi.php?sort=id&output=csv"
MAST_INVOKE_URL = "https://mast.stsci.edu/api/v0/invoke"
MAST_DL_TMPL = "https://mast.stsci.edu/api/v0.1/Download/file/?uri={uri}"
GAIA_TAP_URL = "https://gea.esac.esa.int/tap-server/tap/sync"
SIMBAD_TAP_URL = "https://simbad.harvard.edu/simbad/sim-tap/sync"

# Note: do NOT exclude 'Pl' since the host star is already a known TOI planet host!
SIMBAD_BAD_TOKENS = (
    "EB*", "SB*", "Ell", "CV*", "RRL", "Cep", "TT*", "BY*", "RS*",
    "Al*", "bL*", "WU*", "Mira", "Nova", "XB*", "Sym", "Ecl",
)

HARMONIC_RATIOS = (1.0 / 4.0, 1.0 / 3.0, 0.5, 2.0 / 3.0, 1.0, 1.5, 2.0, 3.0, 4.0)

_thread_local = threading.local()


def get_session() -> requests.Session:
    if not hasattr(_thread_local, "session"):
        s = requests.Session()
        s.headers.update({"User-Agent": "TESS-TOI-Sibling-Hunter/1.0"})
        adapter = requests.adapters.HTTPAdapter(pool_connections=16, pool_maxsize=16, max_retries=1)
        s.mount("https://", adapter)
        s.mount("http://", adapter)
        _thread_local.session = s
    return _thread_local.session


def safe_get_bytes(url: str, deadline_s: float = 35.0) -> bytes | None:
    """Streaming HTTP GET with hard wall-clock deadline so no socket can ever hang."""
    sess = get_session()
    t0 = time.monotonic()
    try:
        with sess.get(url, stream=True, timeout=(10, 20)) as r:
            r.raise_for_status()
            chunks = []
            for chunk in r.iter_content(chunk_size=131072):
                if time.monotonic() - t0 > deadline_s:
                    return None
                if chunk:
                    chunks.append(chunk)
            return b"".join(chunks)
    except Exception:
        return None


def mad_sigma(arr: np.ndarray) -> float:
    arr = arr[np.isfinite(arr)]
    if arr.size < 5:
        return np.nan
    med = np.median(arr)
    return float(1.4826 * np.median(np.abs(arr - med)))


def find_col(df: pd.DataFrame, patterns: list[str]) -> str | None:
    cols_l = {c.strip().lower(): c for c in df.columns}
    for pat in patterns:
        if pat.lower() in cols_l:
            return cols_l[pat.lower()]
    for pat in patterns:
        pl = pat.lower()
        for cl, orig in cols_l.items():
            if pl in cl:
                return orig
    return None


# ---------------------------------------------------------------------------
# 1. ExoFOP TOI & cTOI Target Selection
# ---------------------------------------------------------------------------
def build_toi_target_list(max_pool: int = 300) -> tuple[pd.DataFrame, int, int]:
    """
    Load ExoFOP TOI & cTOI CSVs (local cache first, falling back to network)
    and select bright, clean, single-TOI hosts (CP/KP/PC, Tmag < 11.5,
    R* < 1.3 Rsun, >=2 sectors, no cTOIs, no multi-TOIs).
    """
    if EXOFOP_TOI_CACHE.exists():
        df_toi = pd.read_csv(EXOFOP_TOI_CACHE, low_memory=False)
    else:
        raw_toi = safe_get_bytes(EXOFOP_TOI_URL, deadline_s=45.0)
        if raw_toi is None:
            raise RuntimeError("Failed to download ExoFOP TOI CSV")
        df_toi = pd.read_csv(io.BytesIO(raw_toi), low_memory=False)
    n_toi_raw = len(df_toi)

    ctoi_tics: set[int] = set()
    df_ctoi = None
    if EXOFOP_CTOI_CACHE.exists():
        df_ctoi = pd.read_csv(EXOFOP_CTOI_CACHE, low_memory=False)
    else:
        raw_ctoi = safe_get_bytes(EXOFOP_CTOI_URL, deadline_s=45.0)
        if raw_ctoi is not None:
            df_ctoi = pd.read_csv(io.BytesIO(raw_ctoi), low_memory=False)
    if df_ctoi is not None:
        c_tic = find_col(df_ctoi, ["tic id", "tic_id", "tic"])
        if c_tic:
            ctoi_tics = set(pd.to_numeric(df_ctoi[c_tic], errors="coerce").dropna().astype(np.int64).tolist())

    c_tic = find_col(df_toi, ["tic id", "tic_id", "tic"])
    c_toi = find_col(df_toi, ["toi"])
    c_disp = find_col(df_toi, ["tfopwg disposition", "disposition"])
    c_tmag = find_col(df_toi, ["tess mag", "tmag"])
    c_rstar = find_col(df_toi, ["stellar radius (r_sun)", "stellar radius"])
    c_teff = find_col(df_toi, ["stellar eff temp (k)", "teff"])
    c_per = find_col(df_toi, ["period (days)", "period"])
    c_ep = find_col(df_toi, ["epoch (bjd)", "transit epoch"])
    c_dur = find_col(df_toi, ["duration (hours)", "transit duration"])
    c_ra = find_col(df_toi, ["ra"])
    c_dec = find_col(df_toi, ["dec"])
    c_sec = find_col(df_toi, ["sectors"])

    if not all([c_tic, c_disp, c_tmag, c_rstar, c_per, c_ep, c_dur]):
        raise RuntimeError(f"Missing required ExoFOP TOI columns. Found: {list(df_toi.columns)[:20]}")

    df = df_toi.copy()
    df["tic_int"] = pd.to_numeric(df[c_tic], errors="coerce")
    df = df.dropna(subset=["tic_int"]).copy()
    df["tic_int"] = df["tic_int"].astype(np.int64)

    # Count TOIs per TIC -> keep ONLY single-TOI hosts
    tic_counts = df["tic_int"].value_counts()
    single_tics = set(tic_counts[tic_counts == 1].index.tolist())
    df = df[df["tic_int"].isin(single_tics) & (~df["tic_int"].isin(ctoi_tics))].copy()

    # Filter disposition, brightness, stellar radius, valid ephemeris
    df["disp_clean"] = df[c_disp].astype(str).str.strip().str.upper()
    df["tmag_num"] = pd.to_numeric(df[c_tmag], errors="coerce")
    df["rstar_num"] = pd.to_numeric(df[c_rstar], errors="coerce")
    df["teff_num"] = pd.to_numeric(df[c_teff], errors="coerce") if c_teff else np.nan
    df["per_num"] = pd.to_numeric(df[c_per], errors="coerce")
    df["ep_num"] = pd.to_numeric(df[c_ep], errors="coerce")
    df["dur_hr_num"] = pd.to_numeric(df[c_dur], errors="coerce")
    df["toi_num"] = df[c_toi].astype(str) if c_toi else ""

    # Parse sector count if available
    if c_sec:
        def count_secs(val):
            if pd.isna(val):
                return 0
            toks = [x.strip() for x in str(val).replace(";", ",").split(",") if x.strip().isdigit()]
            return len(set(toks))
        df["n_sec_exofop"] = df[c_sec].apply(count_secs)
    else:
        df["n_sec_exofop"] = 2

    mask = (
        df["disp_clean"].isin(["CP", "KP", "PC"])
        & (df["tmag_num"] < TMAG_MAX)
        & (df["rstar_num"] > 0.1)
        & (df["rstar_num"] < RSTAR_MAX)
        & (df["per_num"] > 0.2)
        & (df["ep_num"] > 0)
        & (df["dur_hr_num"] > 0.2)
        & (df["dur_hr_num"] < 24.0)
        & (df["n_sec_exofop"] >= MIN_SECTORS_PER_STAR)
    )
    df = df[mask].copy()

    # Prioritize confirmed/known planets first, then brightest Tmag (highest SNR for shallow siblings)
    df["disp_rank"] = df["disp_clean"].map({"CP": 0, "KP": 1, "PC": 2}).fillna(3)
    df = df.sort_values(by=["disp_rank", "tmag_num"], ascending=[True, True]).head(max_pool).reset_index(drop=True)

    return df, n_toi_raw, len(ctoi_tics)


# ---------------------------------------------------------------------------
# 2. MAST CAOM Query for SPOC 2-min Light Curves
# ---------------------------------------------------------------------------
def query_mast_spoc_lcs(tic_id: int) -> list[tuple[int, str]]:
    """
    Query MAST CAOM for all 2-min SPOC LC URIs of a TIC ID.
    Returns list of (sector, download_url) sorted by sector descending (most recent first).
    """
    payload = {
        "service": "Mast.Caom.Filtered",
        "format": "json",
        "params": {
            "columns": "obs_id,dataURL,t_exptime,sequence_number",
            "filters": [
                {"paramName": "obs_collection", "values": ["TESS"]},
                {"paramName": "provenance_name", "values": ["SPOC"]},
                {"paramName": "dataproduct_type", "values": ["timeseries"]},
                {"paramName": "target_name", "values": [str(tic_id)]},
            ],
        },
    }
    sess = get_session()
    try:
        r = sess.post(
            MAST_INVOKE_URL,
            data={"request": json.dumps(payload)},
            timeout=(10, 20),
        )
        r.raise_for_status()
        data = r.json()
        rows = data.get("data", [])
    except Exception:
        return []

    by_sector: dict[int, str] = {}
    for row in rows:
        obs_id = str(row.get("obs_id") or "")
        data_url = str(row.get("dataURL") or "")
        sec = row.get("sequence_number")
        texp = row.get("t_exptime")

        if sec is None:
            continue
        try:
            sec_int = int(sec)
        except Exception:
            continue

        # Select 2-minute SPOC light curves (-s_lc.fits)
        if data_url.endswith("-s_lc.fits"):
            uri = data_url
        elif obs_id.endswith("-s") and texp is not None and 100 <= float(texp) <= 150:
            uri = f"mast:TESS/product/{obs_id}_lc.fits"
        else:
            continue

        by_sector[sec_int] = MAST_DL_TMPL.format(uri=uri)

    # Most recent sectors first, capped at MAX_SECTORS_PER_STAR
    out = sorted(by_sector.items(), key=lambda x: x[0], reverse=True)
    return out[:MAX_SECTORS_PER_STAR]


# ---------------------------------------------------------------------------
# 3. Masking Known TOI + Robust Per-Sector Detrending
# ---------------------------------------------------------------------------
def mask_known_toi(time_d: np.ndarray, t0_btjd: float, period_d: float, dur_hr: float) -> np.ndarray:
    """Boolean mask keeping cadences OUTSIDE +/- 1.5 * duration of the known TOI."""
    dur_d = dur_hr / 24.0
    half_mask = 1.5 * dur_d
    phase = ((time_d - t0_btjd + 0.5 * period_d) % period_d) - 0.5 * period_d
    return np.abs(phase) > half_mask


def detrend_sector(time_d: np.ndarray, flux_raw: np.ndarray, win_days: float = 0.8) -> np.ndarray:
    """
    Two-pass iterative rolling-median detrending on 30-min grid per continuous segment.
    Preserves 1-6 hr transits while removing starspots and slow drift.
    """
    med0 = np.nanmedian(flux_raw)
    if not np.isfinite(med0) or med0 <= 0:
        return np.full_like(flux_raw, np.nan)
    flux = flux_raw / med0
    out = np.full_like(flux, np.nan)

    dt = np.diff(time_d)
    split_idx = np.where(dt > GAP_THRESH_DAYS)[0] + 1
    segments = np.split(np.arange(len(time_d)), split_idx)

    win_bins_target = max(11, int(round(win_days * 48.0)))  # 48 bins/day at 30-min bins
    if win_bins_target % 2 == 0:
        win_bins_target += 1

    for idx in segments:
        if len(idx) < 40:
            out[idx] = flux[idx] / np.nanmedian(flux[idx])
            continue
        t_seg = time_d[idx]
        f_seg = flux[idx]
        span = t_seg[-1] - t_seg[0]
        if span < 0.8:
            out[idx] = f_seg / np.nanmedian(f_seg)
            continue

        bin_w = 0.5 / 24.0
        nbins = max(8, int(np.ceil(span / bin_w)))
        edges = np.linspace(t_seg[0], t_seg[-1] + 1e-6, nbins + 1)
        b_idx = np.clip(np.digitize(t_seg, edges) - 1, 0, nbins - 1)
        b_t = 0.5 * (edges[:-1] + edges[1:])
        b_f = np.full(nbins, np.nan)
        for b in range(nbins):
            vals = f_seg[b_idx == b]
            if vals.size > 0:
                b_f[b] = np.nanmedian(vals)

        valid = np.isfinite(b_f)
        if np.sum(valid) < 8:
            out[idx] = f_seg / np.nanmedian(f_seg)
            continue

        b_interp = np.interp(b_t, b_t[valid], b_f[valid])
        win = min(win_bins_target, max(9, (int(np.sum(valid)) // 2) * 2 + 1))
        if win % 2 == 0:
            win += 1

        trend1_b = median_filter(b_interp, size=win, mode="nearest")
        trend1 = np.interp(t_seg, b_t, trend1_b)
        resid1 = f_seg / trend1 - 1.0
        sig1 = mad_sigma(resid1)
        if not np.isfinite(sig1) or sig1 <= 0:
            out[idx] = f_seg / trend1
            continue

        good = (resid1 > -3.0 * sig1) & (resid1 < 4.0 * sig1)
        if np.sum(good) < 30:
            out[idx] = f_seg / trend1
            continue

        b_f2 = np.full(nbins, np.nan)
        t_g, f_g = t_seg[good], f_seg[good]
        b_idx2 = np.clip(np.digitize(t_g, edges) - 1, 0, nbins - 1)
        for b in range(nbins):
            vals = f_g[b_idx2 == b]
            if vals.size > 0:
                b_f2[b] = np.nanmedian(vals)
        valid2 = np.isfinite(b_f2)
        if np.sum(valid2) < 8:
            out[idx] = f_seg / trend1
            continue
        b_interp2 = np.interp(b_t, b_t[valid2], b_f2[valid2])
        trend2_b = median_filter(b_interp2, size=win, mode="nearest")
        trend2 = np.interp(t_seg, b_t, trend2_b)
        out[idx] = f_seg / trend2

    return out


def is_harmonic(p_cand: float, p_toi: float, tol: float = 0.03) -> bool:
    ratio = p_cand / p_toi
    for hr in HARMONIC_RATIOS:
        if abs(ratio - hr) / hr <= tol:
            return True
    return False


# ---------------------------------------------------------------------------
# 4. Multi-Sector Residual BLS + Hardened Vetting
# ---------------------------------------------------------------------------
def search_and_vet_sibling(
    t_all: np.ndarray,
    f_all: np.ndarray,
    sap_all: np.ndarray,
    bkg_z_all: np.ndarray,
    sec_all: np.ndarray,
    p_toi: float,
    r_star: float,
) -> dict | None:
    """
    Run fast binned multi-sector BLS -> fine 2-min BLS refinement ->
    harmonic rejection -> >=2-sector confirmation -> odd/even -> secondary ->
    SAP/PDC -> background check.
    """
    if t_all.size < 1500:
        return None

    sig_glob = mad_sigma(f_all - 1.0)
    if not np.isfinite(sig_glob) or sig_glob <= 0 or sig_glob > 0.015:
        return None

    # Bin each sector to 10-min grid for fast incoherent multi-sector BLS
    # Summing per-sector SNR^2 in quadrature avoids multi-year frequency-grid aliasing!
    bin_d = 10.0 / 1440.0
    sec_binned = []
    for s in np.unique(sec_all):
        m = sec_all == s
        ts, fs = t_all[m], f_all[m]
        if ts.size < 100:
            continue
        b_idx = np.floor((ts - ts[0]) / bin_d).astype(int)
        _, inv = np.unique(b_idx, return_inverse=True)
        cnts = np.bincount(inv)
        sums_t = np.bincount(inv, weights=ts)
        sums_f = np.bincount(inv, weights=fs)
        keep = cnts >= 2
        if np.sum(keep) < 50:
            continue
        bt_s = sums_t[keep] / cnts[keep]
        bf_s = sums_f[keep] / cnts[keep]
        sig_s = mad_sigma(bf_s - 1.0)
        if not np.isfinite(sig_s) or sig_s <= 0:
            continue
        sec_binned.append((int(s), bt_s, bf_s, sig_s))

    if len(sec_binned) < MIN_SECTORS_PER_STAR:
        return None

    # Common frequency grid sized for 27-day sector width (~12,000 frequencies -> never misses a peak!)
    f_min = 1.0 / P_MAX_D
    f_max = 1.0 / P_MIN_D
    n_freq = 12000
    freqs = np.linspace(f_min, f_max, n_freq)
    periods = 1.0 / freqs

    durations = np.array([0.04, 0.06, 0.085, 0.12, 0.16, 0.22])  # 1.0 to 5.3 hr
    durations = durations[durations < 0.4 * P_MIN_D]

    power_sq_sum = np.zeros(n_freq, dtype=float)
    best_dur_per_f = np.full(n_freq, 0.085, dtype=float)
    best_sec_pow = np.zeros(n_freq, dtype=float)
    for _, bt_s, bf_s, sig_s in sec_binned:
        bls_s = BoxLeastSquares(bt_s, bf_s, dy=np.full_like(bf_s, sig_s))
        rs = bls_s.power(periods, durations, objective="snr")
        pw = np.clip(np.nan_to_num(rs.power, nan=0.0), 0.0, None)
        power_sq_sum += pw ** 2
        better = pw > best_sec_pow
        best_sec_pow = np.where(better, pw, best_sec_pow)
        best_dur_per_f = np.where(better, np.nan_to_num(rs.duration, nan=0.085), best_dur_per_f)

    power = np.sqrt(power_sq_sum)

    # Try top 4 distinct non-harmonic peaks
    cand_peaks = []
    p_work = power.copy()
    for _ in range(12):
        idx = int(np.argmax(p_work))
        if p_work[idx] < 6.0:
            break
        p_pk = float(periods[idx])
        d_pk = float(best_dur_per_f[idx])
        # Mask out +/- 2% around this peak for next iteration
        p_work[np.abs(periods - p_pk) / p_pk < 0.02] = 0.0
        if is_harmonic(p_pk, p_toi):
            continue
        cand_peaks.append((p_pk, d_pk))
        if len(cand_peaks) >= 4:
            break

    if not cand_peaks:
        return None

    baseline = float(t_all[-1] - t_all[0])
    # Stitch 10-min binned sectors for super-fast coherent multi-sector fine BLS (~5x faster than unbinned)
    bt_all = np.concatenate([x[1] for x in sec_binned])
    bf_all = np.concatenate([x[2] for x in sec_binned])
    ord_b = np.argsort(bt_all)
    bt_all, bf_all = bt_all[ord_b], bf_all[ord_b]
    sig_b_all = mad_sigma(bf_all - 1.0)
    bls_fine = BoxLeastSquares(bt_all, bf_all, dy=np.full_like(bf_all, sig_b_all))

    # Evaluate each candidate peak with coherent multi-sector fine BLS
    for p_init, dur_init in cand_peaks:
        # Fine frequency grid resolved for the full multi-year baseline
        f0 = 1.0 / p_init
        half_df = max(0.012 * f0, 0.35 / 27.0)
        df_step = 0.08 * dur_init / (p_init * max(baseline, 30.0))
        n_fine = int(min(3000, max(300, (2.0 * half_df) / max(df_step, 1e-7))))
        f_grid = np.linspace(max(f_min, f0 - half_df), min(f_max, f0 + half_df), n_fine)
        p_grid = 1.0 / f_grid
        d_grid = np.clip(dur_init * np.array([0.75, 1.0, 1.25]), 0.025, min(0.30, 0.35 * p_init))

        rf = bls_fine.power(p_grid, d_grid, objective="snr")
        best_i = int(np.argmax(np.nan_to_num(rf.power, nan=0.0)))

        p_sib = float(rf.period[best_i])
        t0_sib = float(rf.transit_time[best_i])
        dur_d = float(rf.duration[best_i])
        dur_hr = dur_d * 24.0

        if is_harmonic(p_sib, p_toi):
            continue

        # Phase-folded masks (phase in days centered at 0)
        ph_d = ((t_all - t0_sib + 0.5 * p_sib) % p_sib) - 0.5 * p_sib
        in_m = np.abs(ph_d) <= 0.5 * dur_d
        core_m = np.abs(ph_d) <= 0.35 * dur_d
        oot_m = (np.abs(ph_d) >= 0.75 * dur_d) & (np.abs(ph_d) <= min(3.0 * dur_d, 0.4 * p_sib))

        n_in = int(np.sum(in_m))
        if n_in < 30 or np.sum(core_m) < 15 or np.sum(oot_m) < 150:
            continue

        oot_med = float(np.median(f_all[oot_m]))
        in_med = float(np.median(f_all[in_m]))
        depth = oot_med - in_med
        if not (DEPTH_MIN <= depth <= DEPTH_MAX):
            continue

        sig_oot = mad_sigma(f_all[oot_m] - oot_med)
        if not np.isfinite(sig_oot) or sig_oot <= 0:
            continue
        snr_total = depth / (sig_oot / math.sqrt(n_in))
        if snr_total < SNR_MIN:
            continue

        # Planet radius check
        rp_re = math.sqrt(depth) * r_star * 109.076
        if not (RP_MIN_RE <= rp_re < RP_MAX_RE):
            continue

        # Count distinct transits (>= 3 transits required)
        tr_nums = np.round((t_all[in_m] - t0_sib) / p_sib).astype(int)
        u_tr, tr_cnts = np.unique(tr_nums, return_counts=True)
        valid_tr = u_tr[tr_cnts >= max(8, int(0.35 * dur_hr * 30.0))]
        if valid_tr.size < 3:
            continue

        # MANDATORY >= 2 independent SPOC sector confirmation
        sec_stats = {}
        n_sec_conf = 0
        best_sec = None
        best_sec_snr = -1.0
        for s in np.unique(sec_all):
            ms = sec_all == s
            ms_in = ms & in_m
            ms_oot = ms & oot_m
            ns_in = int(np.sum(ms_in))
            ns_oot = int(np.sum(ms_oot))
            if ns_in < max(10, int(0.4 * dur_hr * 30.0)) or ns_oot < 40:
                continue
            s_oot_med = float(np.median(f_all[ms_oot]))
            s_depth = s_oot_med - float(np.median(f_all[ms_in]))
            s_sig = mad_sigma(f_all[ms_oot] - s_oot_med)
            s_snr = s_depth / (s_sig / math.sqrt(ns_in)) if (np.isfinite(s_sig) and s_sig > 0) else 0.0
            sec_stats[int(s)] = {
                "depth_ppm": round(s_depth * 1e6, 1),
                "snr": round(float(s_snr), 2),
                "n_in": ns_in,
            }
            if s_snr >= SEC_CONF_SNR_MIN and (0.35 * depth <= s_depth <= 2.3 * depth):
                n_sec_conf += 1
                if s_snr > best_sec_snr:
                    best_sec_snr = float(s_snr)
                    best_sec = int(s)

        if n_sec_conf < MIN_CONF_SECTORS or best_sec is None:
            continue

        # Odd / Even consistency (< 3.0 sigma)
        all_tr_n = np.round((t_all - t0_sib) / p_sib).astype(int)
        odd_m = in_m & ((all_tr_n % 2) != 0)
        even_m = in_m & ((all_tr_n % 2) == 0)
        if np.sum(odd_m) >= 10 and np.sum(even_m) >= 10:
            d_odd = oot_med - float(np.median(f_all[odd_m]))
            d_even = oot_med - float(np.median(f_all[even_m]))
            err_odd = sig_oot / math.sqrt(int(np.sum(odd_m)))
            err_even = sig_oot / math.sqrt(int(np.sum(even_m)))
            odd_even_sig = abs(d_odd - d_even) / math.hypot(err_odd, err_even)
        else:
            odd_even_sig = 0.0
        if odd_even_sig >= ODD_EVEN_MAX_SIG:
            continue

        # Secondary eclipse check at phase 0.5 (< 3.0 sigma vs LOCAL OOT around phase 0.5)
        ph_sec = ((t_all - (t0_sib + 0.5 * p_sib) + 0.5 * p_sib) % p_sib) - 0.5 * p_sib
        sec_in = np.abs(ph_sec) <= 0.5 * dur_d
        sec_oot = (np.abs(ph_sec) >= 0.75 * dur_d) & (np.abs(ph_sec) <= min(3.0 * dur_d, 0.4 * p_sib))
        if np.sum(sec_in) >= 15 and np.sum(sec_oot) >= 40:
            sec_oot_med = float(np.median(f_all[sec_oot]))
            d_sec = sec_oot_med - float(np.median(f_all[sec_in]))
            sec_sig_oot = mad_sigma(f_all[sec_oot] - sec_oot_med)
            sec_snr = d_sec / (sec_sig_oot / math.sqrt(int(np.sum(sec_in)))) if (np.isfinite(sec_sig_oot) and sec_sig_oot > 0) else 0.0
        else:
            sec_snr = 0.0
        if sec_snr >= SECONDARY_MAX_SIG:
            continue
        # Whole-orbit secondary search: eccentric EBs put the second eclipse away from phase 0.5.
        sec_any = eb_guards.scan_secondary_eclipse(t_all, f_all, p_sib, t0_sib, dur_d, depth)
        if eb_guards.secondary_reject_reason(sec_any):
            continue

        # Background check (|bkg_sig| < 3.0)
        bkg_ok = np.isfinite(bkg_z_all)
        if np.sum(bkg_ok & in_m) >= 15 and np.sum(bkg_ok & oot_m) >= 40:
            bkg_sig = float(np.median(bkg_z_all[bkg_ok & in_m]) - np.median(bkg_z_all[bkg_ok & oot_m]))
        else:
            bkg_sig = 0.0
        if abs(bkg_sig) >= BKG_SIG_MAX:
            continue

        # SAP / PDC consistency
        sap_ok = np.isfinite(sap_all)
        if np.sum(sap_ok & in_m) < 20 or np.sum(sap_ok & oot_m) < 80:
            continue
        sap_oot_med = float(np.median(sap_all[sap_ok & oot_m]))
        depth_sap = sap_oot_med - float(np.median(sap_all[sap_ok & in_m]))
        sig_sap = mad_sigma(sap_all[sap_ok & oot_m] - sap_oot_med)
        if depth_sap <= 0 or not np.isfinite(sig_sap) or sig_sap <= 0:
            continue
        sap_pdc_ratio = depth_sap / depth
        snr_sap = depth_sap / (sig_sap / math.sqrt(int(np.sum(sap_ok & in_m))))
        if not (0.50 <= sap_pdc_ratio <= 2.00) or snr_sap < 5.0:
            continue

        return {
            "p_sib_d": p_sib,
            "t0_sib_btjd": t0_sib,
            "dur_hr": dur_hr,
            "depth": depth,
            "depth_ppm": depth * 1e6,
            "snr": float(snr_total),
            "rp_rearth": float(rp_re),
            "n_transits": int(valid_tr.size),
            "n_sec_conf": int(n_sec_conf),
            "best_sec": int(best_sec),
            "sec_stats": sec_stats,
            "odd_even_sig": float(odd_even_sig),
            "sec_snr": float(sec_snr),
            "bkg_sig": float(bkg_sig),
            "sap_pdc_ratio": float(sap_pdc_ratio),
            "_ph_d": ph_d,
            "_f_all": f_all,
            "_sap_all": sap_all,
            "_all_tr_n": all_tr_n,
        }

    return None


# ---------------------------------------------------------------------------
# 5. Gaia DR3, Harvard SIMBAD, and Inline TPF Centroid Vetting
# ---------------------------------------------------------------------------
def check_gaia_single_star(ra: float, dec: float) -> tuple[bool, float, int]:
    """
    Query ESA Gaia DR3 TAP within 5 arcsec.
    Enforce RUWE < 1.25 AND non_single_star == 0.
    """
    if not (np.isfinite(ra) and np.isfinite(dec)):
        return False, np.nan, -1
    adql = (
        f"SELECT TOP 3 source_id, phot_g_mean_mag, ruwe, non_single_star, "
        f"DISTANCE(POINT('ICRS', ra, dec), POINT('ICRS', {ra:.6f}, {dec:.6f})) AS dist_deg "
        f"FROM gaiadr3.gaia_source "
        f"WHERE 1=CONTAINS(POINT('ICRS', ra, dec), CIRCLE('ICRS', {ra:.6f}, {dec:.6f}, 0.0025)) "
        f"ORDER BY phot_g_mean_mag ASC"
    )
    sess = get_session()
    try:
        r = sess.post(
            GAIA_TAP_URL,
            data={"REQUEST": "doQuery", "LANG": "ADQL", "FORMAT": "json", "QUERY": adql},
            timeout=(10, 20),
        )
        r.raise_for_status()
        rows = r.json().get("data", [])
        if not rows:
            return False, np.nan, -1
        row = rows[0]
        ruwe = float(row[2]) if row[2] is not None else np.nan
        nss = int(row[3]) if row[3] is not None else 0
        ok = np.isfinite(ruwe) and (ruwe < GAIA_RUWE_MAX) and (nss == 0)
        return ok, ruwe, nss
    except Exception:
        return False, np.nan, -1


def check_simbad_host(ra: float, dec: float) -> tuple[bool, str]:
    """Query Harvard SIMBAD TAP within 15 arcsec. Exclude EB*/SB*/TT*/CV* (allow Pl!)."""
    if not (np.isfinite(ra) and np.isfinite(dec)):
        return True, "NO_COORDS"
    adql = (
        f"SELECT TOP 5 main_id, otype, otypes FROM basic "
        f"WHERE CONTAINS(POINT('ICRS', ra, dec), CIRCLE('ICRS', {ra:.6f}, {dec:.6f}, 0.0041667)) = 1"
    )
    sess = get_session()
    try:
        r = sess.post(
            SIMBAD_TAP_URL,
            data={"request": "doQuery", "lang": "adql", "format": "json", "query": adql},
            timeout=(10, 20),
        )
        r.raise_for_status()
        rows = r.json().get("data", [])
        if not rows:
            return True, "NONE"
        otypes_all = []
        for row in rows:
            ot = str(row[1] or "")
            ots = str(row[2] or "")
            otypes_all.append(f"{row[0]}:{ot}")
            combined = f"{ot}|{ots}"
            for tok in SIMBAD_BAD_TOKENS:
                if tok in combined:
                    return False, f"{row[0]}:{ot}"
        return True, ";".join(otypes_all[:2])
    except Exception as e:
        return True, f"SIMBAD_ERR:{type(e).__name__}"


def check_tpf_centroid(lc_url: str, t0_sib: float, p_sib: float, dur_hr: float) -> dict | None:
    """Download paired SPOC 2-min TPF and measure Out-minus-In centroid shift (< 0.50 px)."""
    tpf_url = lc_url.replace("-s_lc.fits", "-s_tp.fits")
    raw = safe_get_bytes(tpf_url, deadline_s=40.0)
    if raw is None:
        return None
    try:
        with fits.open(io.BytesIO(raw), memmap=False) as hdul:
            data = hdul[1].data
            t_tpf = np.asarray(data["TIME"], dtype=float)
            flux_cube = np.asarray(data["FLUX"], dtype=float)
            qual = np.asarray(data["QUALITY"], dtype=np.int32)
            ap_raw = np.asarray(hdul[2].data, dtype=np.int32)
    except Exception:
        return None

    ap_mask = (ap_raw & 2) != 0
    if np.sum(ap_mask) < 2:
        ap_mask = np.ones(flux_cube.shape[1:], dtype=bool)

    dur_d = dur_hr / 24.0
    good_t = np.isfinite(t_tpf) & (qual == 0)
    ph_d = ((t_tpf - t0_sib + 0.5 * p_sib) % p_sib) - 0.5 * p_sib
    in_m = good_t & (np.abs(ph_d) <= 0.45 * dur_d)
    oot_m = good_t & (np.abs(ph_d) >= 0.75 * dur_d) & (np.abs(ph_d) <= min(3.0 * dur_d, 0.4 * p_sib))
    if np.sum(in_m) < 10 or np.sum(oot_m) < 30:
        return None

    img_in = np.nanmedian(flux_cube[in_m], axis=0)
    img_oot = np.nanmedian(flux_cube[oot_m], axis=0)
    diff_img = img_oot - img_in

    ny, nx = img_oot.shape
    yy, xx = np.mgrid[0:ny, 0:nx]

    w_oot = np.where(ap_mask & np.isfinite(img_oot) & (img_oot > 0), img_oot, 0.0)
    sum_oot = float(np.sum(w_oot))
    if sum_oot <= 0:
        return None
    x_oot = float(np.sum(xx * w_oot) / sum_oot)
    y_oot = float(np.sum(yy * w_oot) / sum_oot)

    dil_mask = binary_dilation(ap_mask, iterations=1)
    diff_valid = np.where(dil_mask & np.isfinite(diff_img), diff_img, 0.0)
    max_diff = float(np.nanmax(diff_valid))
    if max_diff <= 0:
        return None

    bg_pix = diff_img[(~dil_mask) & np.isfinite(diff_img)]
    diff_noise = mad_sigma(bg_pix) if bg_pix.size >= 8 else mad_sigma(diff_img[np.isfinite(diff_img)])
    diff_snr = max_diff / diff_noise if (np.isfinite(diff_noise) and diff_noise > 0) else 99.0

    w_diff = np.where(diff_valid > 0.20 * max_diff, diff_valid, 0.0)
    sum_diff = float(np.sum(w_diff))
    if sum_diff <= 0:
        return None
    x_diff = float(np.sum(xx * w_diff) / sum_diff)
    y_diff = float(np.sum(yy * w_diff) / sum_diff)

    return {
        "tpf_centroid_px": float(math.hypot(x_diff - x_oot, y_diff - y_oot)),
        "tpf_diff_snr": float(diff_snr),
        "x_oot": x_oot,
        "y_oot": y_oot,
        "x_diff": x_diff,
        "y_diff": y_diff,
        "_diff_img": diff_img,
        "_ap_mask": ap_mask,
    }


# ---------------------------------------------------------------------------
# 6. Process Single TOI Host
# ---------------------------------------------------------------------------
def process_toi_host(row: dict) -> dict:
    tic_id = int(row["tic_int"])
    p_toi = float(row["per_num"])
    ep_raw = float(row["ep_num"])
    t0_toi_btjd = ep_raw - 2457000.0 if ep_raw > 2400000.0 else ep_raw
    dur_toi_hr = float(row["dur_hr_num"])
    r_star = float(row["rstar_num"])
    tmag = float(row["tmag_num"])
    teff = float(row["teff_num"]) if np.isfinite(row["teff_num"]) else np.nan
    toi_str = str(row["toi_num"])
    disp_str = str(row["disp_clean"])

    sec_urls = query_mast_spoc_lcs(tic_id)
    if len(sec_urls) < MIN_SECTORS_PER_STAR:
        return {"status": "few_sectors"}

    t_list, f_list, sap_list, bkg_list, s_list = [], [], [], [], []
    crowdsaps = []
    url_by_sec: dict[int, str] = {}
    ra_hdr, dec_hdr = np.nan, np.nan

    for sec, url in sec_urls:
        raw = safe_get_bytes(url, deadline_s=30.0)
        if raw is None:
            continue
        try:
            with fits.open(io.BytesIO(raw), memmap=False) as hdul:
                h0 = hdul[0].header
                h1 = hdul[1].header
                csap = h1.get("CROWDSAP", np.nan)
                if csap is None or not np.isfinite(float(csap)) or float(csap) <= CROWDSAP_MIN:
                    continue
                if not np.isfinite(ra_hdr):
                    ra_hdr = float(h0.get("RA_OBJ", np.nan))
                    dec_hdr = float(h0.get("DEC_OBJ", np.nan))
                data = hdul[1].data
                t_a = np.asarray(data["TIME"], dtype=float)
                pdc = np.asarray(data["PDCSAP_FLUX"], dtype=float)
                sap = np.asarray(data["SAP_FLUX"], dtype=float)
                bkg = np.asarray(data["SAP_BKG"], dtype=float)
                qual = np.asarray(data["QUALITY"], dtype=np.int32)
        except Exception:
            continue

        good = np.isfinite(t_a) & np.isfinite(pdc) & (pdc > 0) & (qual == 0)
        if np.sum(good) < 400:
            continue

        tc, pdc_c, sap_c, bkg_c = t_a[good], pdc[good], sap[good], bkg[good]
        ord_i = np.argsort(tc)
        tc, pdc_c, sap_c, bkg_c = tc[ord_i], pdc_c[ord_i], sap_c[ord_i], bkg_c[ord_i]

        # Mask out known TOI transits (+/- 1.5 * duration)
        keep_not_toi = mask_known_toi(tc, t0_toi_btjd, p_toi, dur_toi_hr)
        if np.sum(keep_not_toi) < 350:
            continue
        tc = tc[keep_not_toi]
        pdc_c = pdc_c[keep_not_toi]
        sap_c = sap_c[keep_not_toi]
        bkg_c = bkg_c[keep_not_toi]

        f_det = detrend_sector(tc, pdc_c, win_days=0.8)
        sap_det = detrend_sector(tc, sap_c, win_days=0.8)

        bkg_med = np.nanmedian(bkg_c)
        bkg_mad = mad_sigma(bkg_c)
        bkg_z = (bkg_c - bkg_med) / bkg_mad if (np.isfinite(bkg_mad) and bkg_mad > 0) else np.zeros_like(bkg_c)

        fin = np.isfinite(f_det)
        if np.sum(fin) < 300:
            continue

        t_list.append(tc[fin])
        f_list.append(f_det[fin])
        sap_list.append(sap_det[fin])
        bkg_list.append(bkg_z[fin])
        s_list.append(np.full(int(np.sum(fin)), sec, dtype=np.int32))
        crowdsaps.append(float(csap))
        url_by_sec[sec] = url

    if len(t_list) < MIN_SECTORS_PER_STAR:
        return {"status": "few_clean_sectors"}

    t_all = np.concatenate(t_list)
    f_all = np.concatenate(f_list)
    sap_all = np.concatenate(sap_list)
    bkg_all = np.concatenate(bkg_list)
    sec_all = np.concatenate(s_list)
    order = np.argsort(t_all)
    t_all, f_all, sap_all, bkg_all, sec_all = (
        t_all[order], f_all[order], sap_all[order], bkg_all[order], sec_all[order]
    )

    hit = search_and_vet_sibling(t_all, f_all, sap_all, bkg_all, sec_all, p_toi, r_star)
    if hit is None:
        return {"status": "no_sibling", "n_sectors_used": len(t_list)}

    # Gaia DR3 single-star gate (RUWE < 1.25 AND non_single_star == 0)
    gaia_ok, ruwe, nss = check_gaia_single_star(ra_hdr, dec_hdr)
    if not gaia_ok:
        return {"status": "gaia_binary_fail", "n_sectors_used": len(t_list)}

    # Harvard SIMBAD EB/SB/TT* check
    simbad_ok, simbad_otype = check_simbad_host(ra_hdr, dec_hdr)
    if not simbad_ok:
        return {"status": "simbad_eb_fail", "n_sectors_used": len(t_list)}

    # Inline TPF Out-minus-In centroid check (< 0.50 px) on best confirming sector
    best_url = url_by_sec[hit["best_sec"]]
    tpf = check_tpf_centroid(best_url, hit["t0_sib_btjd"], hit["p_sib_d"], hit["dur_hr"])
    if tpf is None:
        return {"status": "tpf_error", "n_sectors_used": len(t_list)}
    if tpf["tpf_centroid_px"] >= TPF_CENTROID_MAX_PX or tpf["tpf_diff_snr"] < 3.0:
        return {"status": "tpf_centroid_fail", "n_sectors_used": len(t_list)}

    hit.update(tpf)
    hit.update({
        "status": "vetted",
        "tic_id": tic_id,
        "known_toi": toi_str,
        "toi_disp": disp_str,
        "p_toi_d": p_toi,
        "tmag": tmag,
        "ra": ra_hdr,
        "dec": dec_hdr,
        "teff": teff,
        "r_star_rsun": r_star,
        "crowdsap_med": float(np.median(crowdsaps)),
        "n_sectors_used": len(t_list),
        "gaia_ruwe": ruwe,
        "gaia_nss": nss,
        "simbad_otype": simbad_otype,
        "best_lc_url": best_url,
    })
    return hit


# ---------------------------------------------------------------------------
# 7. 4-Panel Diagnostic Plotter
# ---------------------------------------------------------------------------
def make_4panel_plot(cand: dict) -> Path:
    tic = cand["tic_id"]
    out_path = PLOTS_DIR / f"TIC_{tic}_sib.png"

    ph_hr = cand["_ph_d"] * 24.0
    f_all = cand["_f_all"]
    sap_all = cand["_sap_all"]
    dur_hr = cand["dur_hr"]
    depth = cand["depth"]
    tr_n = cand["_all_tr_n"]

    fig, axes = plt.subplots(2, 2, figsize=(13, 9), dpi=130)
    fig.suptitle(
        f"TIC {tic} (TOI-{cand['known_toi']} [{cand['toi_disp']}], P_toi={cand['p_toi_d']:.2f}d) -> "
        f"SIBLING P={cand['p_sib_d']:.4f} d | Depth={cand['depth_ppm']:.0f} ppm | "
        f"Rp={cand['rp_rearth']:.2f} Re | SNR={cand['snr']:.1f} ({cand['n_sec_conf']} sec) | "
        f"TPF={cand['tpf_centroid_px']:.2f} px",
        fontsize=10.5,
        fontweight="bold",
    )

    # Panel 1: Phase-folded sibling transit (PDCSAP + SAP)
    ax = axes[0, 0]
    w_hr = max(2.5 * dur_hr, 4.0)
    m_w = np.abs(ph_hr) <= w_hr
    ax.plot(ph_hr[m_w], f_all[m_w], ".", color="#888888", ms=1.8, alpha=0.35, rasterized=True)

    # Binned PDCSAP & SAP
    bin_w = max(0.15, dur_hr / 10.0)
    edges = np.arange(-w_hr, w_hr + bin_w, bin_w)
    bx, by_pdc, by_sap = [], [], []
    for i in range(len(edges) - 1):
        mb = m_w & (ph_hr >= edges[i]) & (ph_hr < edges[i + 1])
        if np.sum(mb) >= 3:
            bx.append(0.5 * (edges[i] + edges[i + 1]))
            by_pdc.append(np.nanmedian(f_all[mb]))
            by_sap.append(np.nanmedian(sap_all[mb]))
    ax.plot(bx, by_pdc, "o", color="#1f77b4", ms=4.5, label="PDCSAP binned")
    ax.plot(bx, by_sap, "s", color="#2ca02c", ms=3.5, alpha=0.75, label=f"SAP binned (ratio={cand['sap_pdc_ratio']:.2f})")
    ax.axvline(-0.5 * dur_hr, color="#d62728", ls="--", lw=1.0, alpha=0.7)
    ax.axvline(0.5 * dur_hr, color="#d62728", ls="--", lw=1.0, alpha=0.7)
    ax.axhline(1.0 - depth, color="#d62728", ls=":", lw=1.2, label=f"Depth={cand['depth_ppm']:.0f} ppm")
    ax.set_title(f"Phase-Folded Sibling | Dur={dur_hr:.2f} hr | N_tr={cand['n_transits']}")
    ax.set_xlabel("Phase from Mid-Transit (hours)")
    ax.set_ylabel("Normalized Flux")
    ax.set_ylim(1.0 - max(2.5 * depth, 0.002), 1.0 + max(1.5 * depth, 0.0015))
    ax.legend(loc="lower right", fontsize=8)
    ax.grid(alpha=0.25)

    # Panel 2: Multi-Sector Depth & SNR Confirmation
    ax = axes[0, 1]
    sec_stats = cand["sec_stats"]
    secs = sorted(sec_stats.keys())
    depths = [sec_stats[s]["depth_ppm"] for s in secs]
    snrs = [sec_stats[s]["snr"] for s in secs]
    x_pos = np.arange(len(secs))
    colors = ["#2ca02c" if sn >= SEC_CONF_SNR_MIN else "#999999" for sn in snrs]
    bars = ax.bar(x_pos, depths, color=colors, alpha=0.85, edgecolor="black")
    ax.axhline(cand["depth_ppm"], color="#d62728", ls="--", lw=1.5, label=f"Combined={cand['depth_ppm']:.0f} ppm")
    for b, sn in zip(bars, snrs):
        ax.text(b.get_x() + b.get_width() / 2.0, max(0, b.get_height()) + 0.04 * cand["depth_ppm"],
                f"SNR={sn:.1f}", ha="center", va="bottom", fontsize=8)
    ax.set_xticks(x_pos)
    ax.set_xticklabels([f"S{s}" for s in secs])
    ax.set_title(f"Per-Sector Confirmation ({cand['n_sec_conf']}/{len(secs)} sectors >= {SEC_CONF_SNR_MIN:.0f}σ)")
    ax.set_ylabel("Transit Depth (ppm)")
    ax.legend(loc="upper right", fontsize=8)
    ax.grid(axis="y", alpha=0.25)

    # Panel 3: Odd vs Even Phase-Folded Comparison
    ax = axes[1, 0]
    odd_mask = m_w & ((tr_n % 2) != 0)
    even_mask = m_w & ((tr_n % 2) == 0)
    bx_o, by_o, bx_e, by_e = [], [], [], []
    for i in range(len(edges) - 1):
        mo = odd_mask & (ph_hr >= edges[i]) & (ph_hr < edges[i + 1])
        me = even_mask & (ph_hr >= edges[i]) & (ph_hr < edges[i + 1])
        if np.sum(mo) >= 2:
            bx_o.append(0.5 * (edges[i] + edges[i + 1]))
            by_o.append(np.nanmedian(f_all[mo]))
        if np.sum(me) >= 2:
            bx_e.append(0.5 * (edges[i] + edges[i + 1]))
            by_e.append(np.nanmedian(f_all[me]))
    ax.plot(bx_o, by_o, "o-", color="#1f77b4", ms=4, lw=1.0, alpha=0.85, label="Odd transits")
    ax.plot(bx_e, by_e, "s-", color="#ff7f0e", ms=4, lw=1.0, alpha=0.85, label="Even transits")
    ax.set_title(
        f"Odd/Even={cand['odd_even_sig']:.2f}σ | Sec@0.5={cand['sec_snr']:+.2f}σ | "
        f"BKG={cand['bkg_sig']:+.2f}σ | RUWE={cand['gaia_ruwe']:.2f}"
    )
    ax.set_xlabel("Phase from Mid-Transit (hours)")
    ax.set_ylabel("Normalized Flux")
    ax.legend(loc="lower right", fontsize=8)
    ax.grid(alpha=0.25)

    # Panel 4: TPF Out-minus-In Difference Image
    ax = axes[1, 1]
    diff_img = cand["_diff_img"]
    ap_mask = cand["_ap_mask"]
    im = ax.imshow(diff_img, origin="lower", cmap="viridis", aspect="equal")
    plt.colorbar(im, ax=ax, fraction=0.046, pad=0.04, label="OOT - IN Flux (e-/s)")
    ys, xs = np.where(ap_mask)
    for y_p, x_p in zip(ys, xs):
        rect = plt.Rectangle((x_p - 0.5, y_p - 0.5), 1, 1, fill=False, edgecolor="white", lw=1.2)
        ax.add_patch(rect)
    ax.plot(cand["x_oot"], cand["y_oot"], "+", color="cyan", ms=12, mew=2.2, label="OOT Target Centroid")
    ax.plot(cand["x_diff"], cand["y_diff"], "x", color="red", ms=10, mew=2.2, label="Diff Image Centroid")
    ax.set_title(
        f"TPF Out-minus-In (S{cand['best_sec']}) | shift={cand['tpf_centroid_px']:.3f} px | diff_SNR={cand['tpf_diff_snr']:.1f}"
    )
    ax.set_xlabel("TPF Column (px)")
    ax.set_ylabel("TPF Row (px)")
    ax.legend(loc="upper right", fontsize=8)

    fig.tight_layout(rect=[0, 0.01, 1, 0.94])
    fig.savefig(out_path)
    plt.close(fig)
    return out_path


# ---------------------------------------------------------------------------
# 8. Main Pipeline
# ---------------------------------------------------------------------------
CSV_COLS = [
    "tic_id", "known_toi", "toi_disp", "p_toi_d", "tmag", "ra", "dec", "teff",
    "r_star_rsun", "p_sib_d", "t0_sib_btjd", "dur_hr", "depth_ppm", "snr",
    "rp_rearth", "n_transits", "n_sectors_used", "n_sec_conf", "best_sec",
    "odd_even_sig", "sec_snr", "crowdsap_med", "bkg_sig", "sap_pdc_ratio",
    "gaia_ruwe", "gaia_nss", "simbad_otype", "tpf_centroid_px", "tpf_diff_snr",
    "sec_stats_json", "plot_path", "best_lc_url",
]


def save_incremental_csv(vetted_rows: list[dict], out_csv: Path):
    if vetted_rows:
        df_out = pd.DataFrame(vetted_rows)
        for c in CSV_COLS:
            if c not in df_out.columns:
                df_out[c] = np.nan
        df_out = df_out[CSV_COLS].sort_values(by=["snr", "tpf_centroid_px"], ascending=[False, True])
    else:
        df_out = pd.DataFrame(columns=CSV_COLS)
    df_out.to_csv(out_csv, index=False)


def main():
    parser = argparse.ArgumentParser(description="Wave 3 Angle C: Known-TOI Coplanar Sibling Planet Hunt")
    parser.add_argument("--max-targets", type=int, default=150, help="Target number of multi-sector TOI hosts to scan")
    args = parser.parse_args()

    t_start = time.time()
    print("=== Wave 3 Angle C: Known-TOI Coplanar Sibling Planet Hunt ===", flush=True)

    df_pool, n_toi_raw, n_ctoi = build_toi_target_list(max_pool=max(300, args.max_targets * 2))
    print(
        f"[INFO] ExoFOP loaded: {n_toi_raw:,} TOIs, {n_ctoi:,} cTOIs -> "
        f"{len(df_pool)} eligible bright single-TOI hosts (Tmag<{TMAG_MAX}, R*<{RSTAR_MAX}, >=2 sec)",
        flush=True,
    )

    out_csv = OUT_DIR / "vetted_toi_siblings.csv"
    save_incremental_csv([], out_csv)

    stats = {
        "target_multi_sector_hosts": args.max_targets,
        "exofop_toi_rows": n_toi_raw,
        "exofop_ctoi_tics": n_ctoi,
        "eligible_pool": len(df_pool),
        "attempted": 0,
        "scanned_multi_sector": 0,
        "few_sectors": 0,
        "few_clean_sectors": 0,
        "no_sibling": 0,
        "gaia_binary_fail": 0,
        "simbad_eb_fail": 0,
        "tpf_error": 0,
        "tpf_centroid_fail": 0,
        "vetted_count": 0,
    }

    vetted: list[dict] = []
    rows_list = df_pool.to_dict(orient="records")

    idx = 0
    chunk_size = 16
    with ThreadPoolExecutor(max_workers=MAX_WORKERS) as ex:
        while idx < len(rows_list) and stats["scanned_multi_sector"] < args.max_targets:
            chunk = rows_list[idx : idx + chunk_size]
            idx += chunk_size
            futures = {ex.submit(process_toi_host, r): r for r in chunk}
            for fut in as_completed(futures):
                stats["attempted"] += 1
                try:
                    res = fut.result()
                except Exception as e:
                    print(f"  [WARN] Worker exception: {e}", flush=True)
                    continue

                st = res.get("status", "error")
                if st in ("few_sectors", "few_clean_sectors"):
                    stats[st] += 1
                    continue

                stats["scanned_multi_sector"] += 1
                if st in stats:
                    stats[st] += 1

                if st == "vetted":
                    stats["vetted_count"] += 1
                    plot_path = make_4panel_plot(res)
                    res["plot_path"] = str(plot_path)
                    res["sec_stats_json"] = json.dumps(res["sec_stats"])
                    clean_row = {k: v for k, v in res.items() if not k.startswith("_") and k not in ("status", "sec_stats")}
                    vetted.append(clean_row)
                    save_incremental_csv(vetted, out_csv)
                    print(
                        f"  [VETTED SIBLING!] TIC {res['tic_id']} (TOI-{res['known_toi']}, P_toi={res['p_toi_d']:.2f}d) -> "
                        f"P_sib={res['p_sib_d']:.4f}d | Depth={res['depth_ppm']:.0f} ppm | "
                        f"Rp={res['rp_rearth']:.2f} Re | SNR={res['snr']:.1f} ({res['n_sec_conf']} sec) | "
                        f"RUWE={res['gaia_ruwe']:.2f} | TPF={res['tpf_centroid_px']:.3f} px",
                        flush=True,
                    )

            print(
                f"  [Progress] attempted={stats['attempted']}, scanned_multi_sec={stats['scanned_multi_sector']}/{args.max_targets}, "
                f"vetted={stats['vetted_count']} ({time.time() - t_start:.0f}s)",
                flush=True,
            )

    stats["elapsed_total_s"] = round(time.time() - t_start, 1)
    summary_path = OUT_DIR / "scan_summary.json"
    summary_path.write_text(json.dumps(stats, indent=2))
    save_incremental_csv(vetted, out_csv)

    print("\n=== WAVE 3 ANGLE C SCAN COMPLETE ===", flush=True)
    print(json.dumps(stats, indent=2), flush=True)
    print(f"Saved {len(vetted)} vetted TOI sibling candidates to {out_csv}", flush=True)


if __name__ == "__main__":
    main()
