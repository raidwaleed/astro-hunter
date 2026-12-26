#!/usr/bin/env python3
"""
Angle 2: Long-Period Single-Transit Exoplanet Hunt (TESS Sectors 75-80)
=======================================================================
Scans 3,000+ fresh bright stars (Tmag < 12.0) across TESS Sectors 75-80
using MAST static sector curl scripts, excluding all known ExoFOP-TESS
TOIs & cTOIs.

Searches specifically for isolated, symmetric, flat-bottom / U-shaped
single transits (warm Jupiters & temperate Saturns missed by SPOC's >=2
transit pipeline):
  - Duration: 3 - 14 hr
  - Depth: 0.15% - 2.5% (1,500 - 25,000 ppm)
  - SNR >= 8.0 (and red-noise binned SNR >= 6.5)
  - >= 18 hr away from sector edges, data gaps (> 6 hr), and momentum dumps
  - CROWDSAP > 0.85
  - |bkg_sig| < 3.0
  - SAP / PDC consistency
  - Harvard SIMBAD EB/SB exclusion
  - Inline TPF Out-minus-In centroid shift < 0.5 px

Outputs:
  - vetted_single_transits.csv
  - scan_summary.json
  - plots/TIC_<tic>_S<sector>.png (4-panel LC + Zoom + BKG + TPF diff)
"""

import io
import json
import math
import os
import re
import sys
import threading
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

os.environ.setdefault("MPLCONFIGDIR", "/tmp/mpl_angle2_cache")

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import requests
from astropy.io import fits
from scipy.ndimage import binary_dilation, median_filter
from scipy.optimize import least_squares

# ---------------------------------------------------------------------------
# Configuration
# ---------------------------------------------------------------------------
OUT_DIR = Path(__file__).resolve().parent
PLOTS_DIR = OUT_DIR / "plots"
PLOTS_DIR.mkdir(parents=True, exist_ok=True)

SECTORS = [75, 76, 77, 78, 79, 80]
TARGET_BRIGHT_PER_SECTOR = 600   # 6 sectors * 600 = 3,600 bright stars (Tmag < 12.0)
MAX_DOWNLOADS_PER_SECTOR = 1300  # cap per sector to keep runtime predictable
MAX_WORKERS = 8
RNG_SEED = 20260208

# Transit & vetting thresholds
TMAG_MAX = 12.0
CROWDSAP_MIN = 0.85
EDGE_BUFFER_DAYS = 0.75          # 18 hr from sector edges, gaps, momentum dumps
GAP_THRESH_DAYS = 0.25           # 6 hr gap defines segment boundary
DUR_MIN_HR = 3.0
DUR_MAX_HR = 14.0
DEPTH_MIN = 0.0015               # 0.15% (1500 ppm)
DEPTH_MAX = 0.025                # 2.5% (25000 ppm)
SNR_MIN = 8.0
SNR_RED_MIN = 6.5
TAU_FRAC_MAX = 0.40              # reject sharp V-shaped grazing EBs (0.5 = pure V)
BKG_SIG_MAX = 3.0
TPF_CENTROID_MAX_PX = 0.50
MAX_RP_REARTH = 20.0             # sanity cap when stellar radius is known

EXOFOP_TOI_URL = "https://exofop.ipac.caltech.edu/tess/download_toi.php?sort=id&output=csv"
EXOFOP_CTOI_URL = "https://exofop.ipac.caltech.edu/tess/download_ctoi.php?sort=id&output=csv"
SIMBAD_TAP_URL = "https://simbad.harvard.edu/simbad/sim-tap/sync"
SECTOR_CURL_TMPL = "https://archive.stsci.edu/missions/tess/download_scripts/sector/tesscurl_sector_{sector}_lc.sh"

SIMBAD_BAD_TOKENS = (
    "EB*", "SB*", "Ell", "CV*", "RRL", "Cep", "Puls", "BY*", "RS*",
    "Al*", "bL*", "WU*", "dS*", "gD*", "SX*", "Mira", "LPV", "Nova",
    "XB*", "HMX", "LMX", "Sym", "Ecl", "Bin",
)

_thread_local = threading.local()


def get_session() -> requests.Session:
    if not hasattr(_thread_local, "session"):
        s = requests.Session()
        s.headers.update({"User-Agent": "TESS-SingleTransit-Hunter/1.0"})
        adapter = requests.adapters.HTTPAdapter(pool_connections=16, pool_maxsize=16, max_retries=2)
        s.mount("https://", adapter)
        s.mount("http://", adapter)
        _thread_local.session = s
    return _thread_local.session


def mad_sigma(arr: np.ndarray) -> float:
    arr = arr[np.isfinite(arr)]
    if arr.size < 5:
        return np.nan
    med = np.median(arr)
    return float(1.4826 * np.median(np.abs(arr - med)))


# ---------------------------------------------------------------------------
# 1. ExoFOP TOI & cTOI Exclusion List
# ---------------------------------------------------------------------------
def fetch_known_tics() -> set[int]:
    known: set[int] = set()
    sess = get_session()
    for label, url in [("TOI", EXOFOP_TOI_URL), ("cTOI", EXOFOP_CTOI_URL)]:
        # Fail closed: without this list, known TOIs crowd uncatalogued signals out of the shortlist.
        cache_p = OUT_DIR / f"exofop_{label.lower()}_cache.csv"
        vals, src, last_err = None, "", None
        for attempt in range(4):
            try:
                if attempt == 0:
                    if not (cache_p.exists() and (time.time() - cache_p.stat().st_mtime) < 7 * 86400):
                        continue
                    df, src = pd.read_csv(cache_p, low_memory=False), f"cache {cache_p}"
                else:
                    r = sess.get(url, timeout=(15, 120))
                    r.raise_for_status()
                    df, src = pd.read_csv(io.StringIO(r.text), low_memory=False), "network"
                tic_col = None
                for c in df.columns:
                    cl = c.strip().lower()
                    if cl in ("tic id", "tic_id", "tic", "ticid") or "tic" in cl:
                        tic_col = c
                        break
                if tic_col is None:
                    last_err = f"no TIC column in {list(df.columns)[:8]}"
                else:
                    got = pd.to_numeric(df[tic_col], errors="coerce").dropna().astype(np.int64)
                    if got.nunique() >= 1000:
                        vals = got
                        if src == "network":
                            try:
                                df.to_csv(cache_p, index=False)
                            except OSError:
                                pass
                        break
                    last_err = f"only {got.nunique()} TICs (truncated?)"
            except Exception as e:
                last_err = e
            if attempt > 0:
                time.sleep(5 * attempt)
        if vals is None:
            raise RuntimeError(f"could not load the ExoFOP {label} list from {url} ({last_err}); refusing to run without it")
        known.update(int(x) for x in vals)
        print(f"[INFO] Loaded {len(vals):,} {label} rows from {src} (total unique excluded TICs: {len(known):,})", flush=True)
    return known


# ---------------------------------------------------------------------------
# 2. MAST Static Sector Curl Script Parser
# ---------------------------------------------------------------------------
URL_RE = re.compile(r"(https?://[^\s\"']+-s_lc\.fits)")
TIC_RE = re.compile(r"-s(\d{4})-(\d{16})-\d{4}-s_lc\.fits")


def fetch_sector_urls(sector: int) -> list[tuple[int, str]]:
    url = SECTOR_CURL_TMPL.format(sector=sector)
    sess = get_session()
    try:
        r = sess.get(url, timeout=60)
        r.raise_for_status()
    except Exception as e:
        print(f"[WARN] Sector {sector}: failed to download curl script ({e})", flush=True)
        return []

    entries: list[tuple[int, str]] = []
    seen_local: set[int] = set()
    for line in r.text.splitlines():
        if "-s_lc.fits" not in line:
            continue
        m_url = URL_RE.search(line)
        m_tic = TIC_RE.search(line)
        if not m_url or not m_tic:
            continue
        tic_id = int(m_tic.group(2))
        if tic_id in seen_local:
            continue
        seen_local.add(tic_id)
        entries.append((tic_id, m_url.group(1)))
    return entries


# ---------------------------------------------------------------------------
# 3. Detrending & Single-Transit Search
# ---------------------------------------------------------------------------
def detrend_lightcurve(time_d: np.ndarray, flux_raw: np.ndarray) -> np.ndarray:
    """
    Two-pass 2.5-3.0 day rolling-median detrending on 30-min binned grid
    per continuous segment. Preserves 3-14 hr transits while removing
    stellar rotation and slow instrumental drift.
    """
    med0 = np.nanmedian(flux_raw)
    if not np.isfinite(med0) or med0 <= 0:
        return np.full_like(flux_raw, np.nan)
    flux = flux_raw / med0
    out = np.full_like(flux, np.nan)

    # Split into continuous segments separated by gaps > GAP_THRESH_DAYS
    dt = np.diff(time_d)
    split_idx = np.where(dt > GAP_THRESH_DAYS)[0] + 1
    segments = np.split(np.arange(len(time_d)), split_idx)

    for idx in segments:
        if len(idx) < 60:
            out[idx] = flux[idx]
            continue
        t_seg = time_d[idx]
        f_seg = flux[idx]
        span = t_seg[-1] - t_seg[0]
        if span < 1.5:
            out[idx] = f_seg / np.nanmedian(f_seg)
            continue

        # Bin to 30-min grid for fast median filtering
        bin_w = 0.5 / 24.0
        nbins = max(10, int(np.ceil(span / bin_w)))
        edges = np.linspace(t_seg[0], t_seg[-1] + 1e-6, nbins + 1)
        b_idx = np.clip(np.digitize(t_seg, edges) - 1, 0, nbins - 1)
        b_t = 0.5 * (edges[:-1] + edges[1:])
        b_f = np.full(nbins, np.nan)
        for b in range(nbins):
            vals = f_seg[b_idx == b]
            if vals.size > 0:
                b_f[b] = np.nanmedian(vals)

        valid = np.isfinite(b_f)
        if np.sum(valid) < 10:
            out[idx] = f_seg / np.nanmedian(f_seg)
            continue

        # Interpolate empty bins
        b_interp = np.interp(b_t, b_t[valid], b_f[valid])
        # Pass 1: 3.0-day window (144 bins of 30 min)
        win1 = min(145, max(15, (np.sum(valid) // 2) * 2 + 1))
        if win1 % 2 == 0:
            win1 += 1
        trend1_b = median_filter(b_interp, size=win1, mode="nearest")
        trend1 = np.interp(t_seg, b_t, trend1_b)
        resid1 = f_seg / trend1 - 1.0
        sig1 = mad_sigma(resid1)
        if not np.isfinite(sig1) or sig1 <= 0:
            out[idx] = f_seg / trend1
            continue

        # Mask out negative dips (> 3 sigma below trend) and positive flares (> 4 sigma)
        mask_good = (resid1 > -3.0 * sig1) & (resid1 < 4.0 * sig1)
        if np.sum(mask_good) < 40:
            out[idx] = f_seg / trend1
            continue

        # Pass 2: re-bin masked flux and smooth with 2.5-day window (121 bins)
        b_f2 = np.full(nbins, np.nan)
        t_g = t_seg[mask_good]
        f_g = f_seg[mask_good]
        b_idx2 = np.clip(np.digitize(t_g, edges) - 1, 0, nbins - 1)
        for b in range(nbins):
            vals = f_g[b_idx2 == b]
            if vals.size > 0:
                b_f2[b] = np.nanmedian(vals)
        valid2 = np.isfinite(b_f2)
        if np.sum(valid2) < 10:
            out[idx] = f_seg / trend1
            continue
        b_interp2 = np.interp(b_t, b_t[valid2], b_f2[valid2])
        win2 = min(121, max(15, (np.sum(valid2) // 2) * 2 + 1))
        if win2 % 2 == 0:
            win2 += 1
        trend2_b = median_filter(b_interp2, size=win2, mode="nearest")
        trend2 = np.interp(t_seg, b_t, trend2_b)
        out[idx] = f_seg / trend2

    return out


def trapezoid_model(t: np.ndarray, t0: float, depth: float, t14: float, tau_frac: float, c0: float) -> np.ndarray:
    """Symmetric flat-bottom / U-shaped trapezoid transit model."""
    dt = np.abs(t - t0)
    half_dur = 0.5 * t14
    tau = max(1e-5, tau_frac * t14)
    half_flat = max(0.0, half_dur - tau)

    flux = np.full_like(t, c0, dtype=float)
    in_flat = dt <= half_flat
    flux[in_flat] = c0 - depth
    in_slope = (dt > half_flat) & (dt < half_dur)
    if np.any(in_slope):
        frac = (half_dur - dt[in_slope]) / tau
        flux[in_slope] = c0 - depth * np.clip(frac, 0.0, 1.0)
    return flux


def build_bad_edge_times(time_all: np.ndarray, qual_all: np.ndarray, time_clean: np.ndarray) -> np.ndarray:
    """Collect sector start/end, gap edges (>6 hr), and momentum dump timestamps (QUALITY & 32)."""
    edges: list[float] = [float(time_clean[0]), float(time_clean[-1])]
    dt = np.diff(time_clean)
    gap_idx = np.where(dt > GAP_THRESH_DAYS)[0]
    for g in gap_idx:
        edges.append(float(time_clean[g]))
        edges.append(float(time_clean[g + 1]))
    # Momentum dumps (Reaction Wheel Desaturation = bit 5 = 32)
    desat_mask = (qual_all & 32) != 0
    if np.any(desat_mask):
        t_desat = time_all[desat_mask]
        t_desat = t_desat[np.isfinite(t_desat)]
        if t_desat.size > 0:
            edges.extend(t_desat.tolist())
    return np.array(edges, dtype=float)


def search_single_transit(
    time_d: np.ndarray,
    flux_det: np.ndarray,
    sap_flux: np.ndarray,
    sap_bkg: np.ndarray,
    bad_edges: np.ndarray,
) -> dict | None:
    """
    Fast multi-duration matched box scan followed by precision trapezoid fit,
    isolation check, symmetry check, SAP/PDC check, and background check.
    """
    if time_d.size < 500:
        return None

    # Point-to-point and global robust scatter
    sig_pt = mad_sigma(np.diff(flux_det)) / math.sqrt(2.0)
    sig_glob = mad_sigma(flux_det - 1.0)
    sig_base = max(sig_pt, sig_glob)
    if not np.isfinite(sig_base) or sig_base <= 0 or sig_base > 0.02:
        return None

    # Bin to 10-minute uniform grid for rapid multi-duration convolution
    bin_d = 10.0 / 1440.0
    t_start, t_end = float(time_d[0]), float(time_d[-1])
    nbins = int(np.ceil((t_end - t_start) / bin_d))
    if nbins < 150:
        return None
    bin_idx = np.clip(((time_d - t_start) / bin_d).astype(int), 0, nbins - 1)

    sums = np.bincount(bin_idx, weights=flux_det, minlength=nbins)
    cnts = np.bincount(bin_idx, minlength=nbins)
    b_t = t_start + (np.arange(nbins) + 0.5) * bin_d
    b_f = np.where(cnts > 0, sums / np.maximum(cnts, 1), 0.0)
    b_w = (cnts > 0).astype(float)

    # Precompute mask of bins >= 18 hr from any bad edge / momentum dump
    # Vectorized distance to nearest bad edge
    dist_edge = np.min(np.abs(b_t[:, None] - bad_edges[None, :]), axis=1)
    safe_bin = dist_edge >= EDGE_BUFFER_DAYS

    if not np.any(safe_bin):
        return None

    # Multi-duration scan (3 to 13.5 hr)
    trial_durs_hr = [3.0, 4.5, 6.0, 8.0, 10.5, 13.5]
    best = None  # (snr, t0, dur_hr, depth)
    # Also track per-bin max SNR across durations for isolation check
    snr_curve = np.zeros(nbins, dtype=float)
    depth_curve = np.zeros(nbins, dtype=float)

    for dur_hr in trial_durs_hr:
        k_in = max(3, int(round(dur_hr * 6.0)))  # 6 bins per hour (10-min bins)
        if k_in % 2 == 0:
            k_in += 1
        k_out = 2 * k_in  # flanking OOT windows

        # In-transit moving sums
        ker_in = np.ones(k_in, dtype=float)
        w_in = np.convolve(b_w, ker_in, mode="same")
        s_in = np.convolve(b_f * b_w, ker_in, mode="same")

        # Local flanking OOT windows: [t - 2.5*D, t - 0.75*D] and [t + 0.75*D, t + 2.5*D]
        half_in = k_in // 2
        gap_b = max(2, k_in // 4)
        ker_tot = np.zeros(2 * (half_in + gap_b + k_out) + 1, dtype=float)
        ker_tot[:k_out] = 1.0
        ker_tot[-k_out:] = 1.0

        w_out = np.convolve(b_w, ker_tot, mode="same")
        s_out = np.convolve(b_f * b_w, ker_tot, mode="same")

        valid = (w_in >= 0.75 * k_in) & (w_out >= 0.5 * (2 * k_out))
        mean_in = np.where(valid, s_in / np.maximum(w_in, 1.0), 1.0)
        mean_out = np.where(valid, s_out / np.maximum(w_out, 1.0), 1.0)
        depth = np.where(valid, mean_out - mean_in, 0.0)

        # Approximate 2-min cadence count inside transit (5 cadences per 10-min bin)
        n_cad_approx = w_in * 5.0
        snr = np.where(valid, depth / (sig_base / np.sqrt(np.maximum(n_cad_approx, 1.0))), 0.0)

        # Update global curves (even outside safe_bin, so we catch periodic EBs anywhere in sector!)
        better = snr > snr_curve
        snr_curve = np.where(better, snr, snr_curve)
        depth_curve = np.where(better, depth, depth_curve)

        # Candidate search restricted to safe_bin and depth range
        cand_mask = safe_bin & valid & (depth >= 0.0012) & (depth <= 0.030) & (snr >= 7.0)
        if np.any(cand_mask):
            idx_max = int(np.argmax(np.where(cand_mask, snr, -1.0)))
            s_val = float(snr[idx_max])
            if best is None or s_val > best[0]:
                best = (s_val, float(b_t[idx_max]), float(dur_hr), float(depth[idx_max]))

    if best is None:
        return None

    _, t0_init, dur_init_hr, depth_init = best
    dur_init_d = dur_init_hr / 24.0

    # Isolation check: reject if another comparable dip exists anywhere in sector (>= 1.5*D away)
    far_mask = np.abs(b_t - t0_init) >= max(1.5 * dur_init_d, 0.75)
    if np.any(far_mask):
        other_dips = far_mask & (depth_curve >= 0.45 * depth_init) & (snr_curve >= 5.5)
        if np.any(other_dips):
            return None

    # Extract unbinned 2-min window around t0_init for precision trapezoid fit
    half_win = max(2.5 * dur_init_d, 0.8)
    win_mask = np.abs(time_d - t0_init) <= half_win
    t_w = time_d[win_mask]
    f_w = flux_det[win_mask]
    sap_w = sap_flux[win_mask]
    bkg_w = sap_bkg[win_mask]

    if t_w.size < 120:
        return None

    # Fit symmetric trapezoid via bounded least squares
    p0 = [t0_init, np.clip(depth_init, 0.001, 0.03), dur_init_d, 0.15, 1.0]
    lb = [t0_init - 0.35 * dur_init_d, 0.0005, 1.5 / 24.0, 0.01, 0.98]
    ub = [t0_init + 0.35 * dur_init_d, 0.050, 18.0 / 24.0, 0.50, 1.02]

    def residuals(p):
        return trapezoid_model(t_w, p[0], p[1], p[2], p[3], p[4]) - f_w

    try:
        res = least_squares(residuals, p0, bounds=(lb, ub), loss="soft_l1", f_scale=sig_base, max_nfev=300)
    except Exception:
        return None

    t0_fit, depth_fit, t14_fit, tau_frac_fit, c0_fit = [float(x) for x in res.x]
    dur_hr = t14_fit * 24.0

    # Strict edge check on refined t0_fit
    if float(np.min(np.abs(t0_fit - bad_edges))) < EDGE_BUFFER_DAYS:
        return None

    # Strict parameter bounds from brief
    if not (DUR_MIN_HR <= dur_hr <= DUR_MAX_HR):
        return None
    if not (DEPTH_MIN <= depth_fit <= DEPTH_MAX):
        return None
    if tau_frac_fit > TAU_FRAC_MAX:
        return None

    # In-transit and local OOT masks
    in_mask = np.abs(t_w - t0_fit) <= 0.5 * t14_fit
    core_mask = np.abs(t_w - t0_fit) <= 0.30 * t14_fit
    oot_mask = (np.abs(t_w - t0_fit) >= 0.65 * t14_fit) & (np.abs(t_w - t0_fit) <= 2.5 * t14_fit)

    n_in = int(np.sum(in_mask))
    n_oot = int(np.sum(oot_mask))
    expected_n_in = dur_hr * 30.0  # 30 cadences/hr at 2-min cadence
    if n_in < max(60, int(0.70 * expected_n_in)) or n_oot < 100 or np.sum(core_mask) < 20:
        return None

    # Local OOT scatter & exact SNR
    sig_oot = mad_sigma(f_w[oot_mask] - c0_fit)
    if not np.isfinite(sig_oot) or sig_oot <= 0:
        return None
    snr = depth_fit / (sig_oot / math.sqrt(n_in))
    if snr < SNR_MIN:
        return None

    # Red-noise binned SNR (30-min bins on OOT)
    oot_t = t_w[oot_mask]
    oot_f = f_w[oot_mask] - c0_fit
    b30 = np.floor((oot_t - oot_t[0]) / (0.5 / 24.0)).astype(int)
    u_bins = np.unique(b30)
    if u_bins.size >= 8:
        b30_vals = np.array([np.median(oot_f[b30 == b]) for b in u_bins])
        sig_30 = mad_sigma(b30_vals)
        if np.isfinite(sig_30) and sig_30 > 0:
            n_30_in = max(1.0, dur_hr / 0.5)
            snr_red = depth_fit / (sig_30 / math.sqrt(n_30_in))
        else:
            snr_red = snr
    else:
        snr_red = snr
    if snr_red < SNR_RED_MIN:
        return None

    # Goodness of fit & flare/spike rejection
    model_w = trapezoid_model(t_w, t0_fit, depth_fit, t14_fit, tau_frac_fit, c0_fit)
    in_resid_sig = mad_sigma(f_w[in_mask] - model_w[in_mask])
    if in_resid_sig > 2.8 * sig_oot:
        return None
    # Reject positive flare/overshoot spike right next to transit
    if np.nanpercentile(f_w[oot_mask] - c0_fit, 99.5) > 2.5 * depth_fit:
        return None

    # Symmetry check (left half vs right half of transit)
    left_in = (t_w >= t0_fit - 0.5 * t14_fit) & (t_w < t0_fit)
    right_in = (t_w >= t0_fit) & (t_w <= t0_fit + 0.5 * t14_fit)
    if np.sum(left_in) < 20 or np.sum(right_in) < 20:
        return None
    d_left = c0_fit - float(np.median(f_w[left_in]))
    d_right = c0_fit - float(np.median(f_w[right_in]))
    if d_left <= 0 or d_right <= 0:
        return None
    sym_asym = abs(d_left - d_right) / depth_fit
    if sym_asym > 0.35:
        return None

    # OOT baseline step check (kills step functions / thermal jumps)
    oot_left = (t_w < t0_fit - 0.65 * t14_fit) & oot_mask
    oot_right = (t_w > t0_fit + 0.65 * t14_fit) & oot_mask
    if np.sum(oot_left) < 30 or np.sum(oot_right) < 30:
        return None
    oot_step = abs(float(np.median(f_w[oot_left]) - np.median(f_w[oot_right]))) / depth_fit
    if oot_step > 0.35:
        return None

    # Background check: |bkg_sig| < 3.0
    bkg_ok = np.isfinite(bkg_w)
    if np.sum(bkg_ok & in_mask) >= 15 and np.sum(bkg_ok & oot_mask) >= 30:
        bkg_in_med = float(np.median(bkg_w[bkg_ok & in_mask]))
        bkg_oot_vals = bkg_w[bkg_ok & oot_mask]
        bkg_oot_med = float(np.median(bkg_oot_vals))
        bkg_mad = mad_sigma(bkg_oot_vals)
        bkg_sig = (bkg_in_med - bkg_oot_med) / bkg_mad if (np.isfinite(bkg_mad) and bkg_mad > 0) else 0.0
    else:
        bkg_sig = 0.0
    if abs(bkg_sig) >= BKG_SIG_MAX:
        return None

    # SAP / PDC consistency check
    sap_ok = np.isfinite(sap_w)
    if np.sum(sap_ok & core_mask) < 15 or np.sum(sap_ok & oot_mask) < 40:
        return None
    # Linear detrend of local SAP OOT baseline
    t_so = t_w[sap_ok & oot_mask] - t0_fit
    f_so = sap_w[sap_ok & oot_mask]
    poly = np.polyfit(t_so, f_so, 1)
    sap_base = np.polyval(poly, t_w - t0_fit)
    if np.any(sap_base <= 0):
        return None
    sap_norm = sap_w / sap_base
    depth_sap = 1.0 - float(np.median(sap_norm[sap_ok & core_mask]))
    sig_sap = mad_sigma(sap_norm[sap_ok & oot_mask] - 1.0)
    if depth_sap <= 0 or not np.isfinite(sig_sap) or sig_sap <= 0:
        return None
    sap_pdc_ratio = depth_sap / depth_fit
    snr_sap = depth_sap / (sig_sap / math.sqrt(int(np.sum(sap_ok & in_mask))))
    if not (0.50 <= sap_pdc_ratio <= 2.00) or snr_sap < 5.0:
        return None

    p_min_obs_d = float(max(t0_fit - time_d[0], time_d[-1] - t0_fit))

    return {
        "t0_btjd": t0_fit,
        "duration_hr": dur_hr,
        "depth": depth_fit,
        "depth_ppm": depth_fit * 1e6,
        "tau_frac": tau_frac_fit,
        "c0": c0_fit,
        "snr": float(snr),
        "snr_red": float(snr_red),
        "bkg_sig": float(bkg_sig),
        "sap_pdc_ratio": float(sap_pdc_ratio),
        "sym_asym": float(sym_asym),
        "oot_step": float(oot_step),
        "p_min_obs_d": p_min_obs_d,
        # Save arrays for plotting if candidate passes SIMBAD & TPF
        "_time_full": time_d,
        "_flux_full": flux_det,
        "_bad_edges": bad_edges,
        "_t_w": t_w,
        "_f_w": f_w,
        "_sap_norm_w": sap_norm,
        "_bkg_w": bkg_w,
    }


# ---------------------------------------------------------------------------
# 4. Harvard SIMBAD EB/SB Exclusion
# ---------------------------------------------------------------------------
def check_simbad(ra: float, dec: float) -> tuple[bool, str]:
    """
    Query Harvard SIMBAD TAP within 30 arcsec.
    Returns (is_clean, otype_summary).
    """
    if not (np.isfinite(ra) and np.isfinite(dec)):
        return True, "NO_COORDS"
    adql = (
        f"SELECT TOP 5 main_id, otype, otypes FROM basic "
        f"WHERE CONTAINS(POINT('ICRS', ra, dec), CIRCLE('ICRS', {ra:.6f}, {dec:.6f}, 0.0083333)) = 1"
    )
    sess = get_session()
    try:
        r = sess.post(
            SIMBAD_TAP_URL,
            data={"request": "doQuery", "lang": "adql", "format": "json", "query": adql},
            timeout=25,
        )
        r.raise_for_status()
        payload = r.json()
        rows = payload.get("data", [])
        if not rows:
            return True, "NONE"
        otypes_all = []
        for row in rows:
            ot = str(row[1] or "")
            ots = str(row[2] or "")
            otypes_all.append(ot)
            combined = f"{ot}|{ots}"
            for tok in SIMBAD_BAD_TOKENS:
                if tok in combined:
                    return False, f"{row[0]}:{ot}"
        return True, ";".join(otypes_all[:3])
    except Exception as e:
        return True, f"SIMBAD_ERR:{type(e).__name__}"


# ---------------------------------------------------------------------------
# 5. Inline TPF Out-minus-In Centroid Check (< 0.5 px)
# ---------------------------------------------------------------------------
def check_tpf_centroid(lc_url: str, t0: float, dur_hr: float) -> dict | None:
    """
    Download paired SPOC 2-min TPF (_lc.fits -> _tp.fits), construct
    Out-minus-In difference image, and measure centroid shift in pixels.
    """
    tpf_url = lc_url.replace("-s_lc.fits", "-s_tp.fits")
    sess = get_session()
    try:
        r = sess.get(tpf_url, timeout=45)
        r.raise_for_status()
        bio = io.BytesIO(r.content)
        with fits.open(bio, memmap=False) as hdul:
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

    t14 = dur_hr / 24.0
    good_t = np.isfinite(t_tpf) & (qual == 0)
    in_m = good_t & (np.abs(t_tpf - t0) <= 0.35 * t14)
    oot_m = good_t & (np.abs(t_tpf - t0) >= 0.75 * t14) & (np.abs(t_tpf - t0) <= 2.5 * t14)
    if np.sum(in_m) < 15 or np.sum(oot_m) < 40:
        return None

    img_in = np.nanmedian(flux_cube[in_m], axis=0)
    img_oot = np.nanmedian(flux_cube[oot_m], axis=0)
    diff_img = img_oot - img_in

    ny, nx = img_oot.shape
    yy, xx = np.mgrid[0:ny, 0:nx]

    # Target centroid from OOT image within optimal aperture
    w_oot = np.where(ap_mask & np.isfinite(img_oot) & (img_oot > 0), img_oot, 0.0)
    sum_oot = float(np.sum(w_oot))
    if sum_oot <= 0:
        return None
    x_oot = float(np.sum(xx * w_oot) / sum_oot)
    y_oot = float(np.sum(yy * w_oot) / sum_oot)

    # Difference image centroid within aperture dilated by 1 pixel (catches nearby background EBs)
    dil_mask = binary_dilation(ap_mask, iterations=1)
    diff_valid = np.where(dil_mask & np.isfinite(diff_img), diff_img, 0.0)
    max_diff = float(np.nanmax(diff_valid))
    if max_diff <= 0:
        return None

    # Estimate pixel-level background noise of diff_img outside dilated aperture
    bg_pix = diff_img[(~dil_mask) & np.isfinite(diff_img)]
    diff_noise = mad_sigma(bg_pix) if bg_pix.size >= 8 else mad_sigma(diff_img[np.isfinite(diff_img)])
    diff_snr = max_diff / diff_noise if (np.isfinite(diff_noise) and diff_noise > 0) else 99.0

    # Flux-weighted centroid of positive pixels above 20% of peak in dilated aperture
    w_diff = np.where(diff_valid > 0.20 * max_diff, diff_valid, 0.0)
    sum_diff = float(np.sum(w_diff))
    if sum_diff <= 0:
        return None
    x_diff = float(np.sum(xx * w_diff) / sum_diff)
    y_diff = float(np.sum(yy * w_diff) / sum_diff)

    shift_px = float(math.hypot(x_diff - x_oot, y_diff - y_oot))
    return {
        "tpf_centroid_px": shift_px,
        "tpf_diff_snr": float(diff_snr),
        "x_oot": x_oot,
        "y_oot": y_oot,
        "x_diff": x_diff,
        "y_diff": y_diff,
        "_diff_img": diff_img,
        "_ap_mask": ap_mask,
    }


# ---------------------------------------------------------------------------
# 6. Worker Function per Light Curve URL
# ---------------------------------------------------------------------------
def process_target(sector: int, tic_id: int, url: str) -> dict:
    """
    Download one SPOC 2-min LC FITS in memory, check Tmag & CROWDSAP,
    search for isolated single transit, and run SIMBAD + TPF vetting.
    """
    sess = get_session()
    try:
        r = sess.get(url, timeout=35)
        r.raise_for_status()
        bio = io.BytesIO(r.content)
        with fits.open(bio, memmap=False) as hdul:
            h0 = hdul[0].header
            h1 = hdul[1].header
            tmag = h0.get("TESSMAG", np.nan)
            if tmag is None or not np.isfinite(float(tmag)) or float(tmag) >= TMAG_MAX:
                return {"status": "faint"}

            crowdsap = h1.get("CROWDSAP", np.nan)
            if crowdsap is None or not np.isfinite(float(crowdsap)) or float(crowdsap) <= CROWDSAP_MIN:
                return {"status": "crowded"}

            ra = float(h0.get("RA_OBJ", np.nan))
            dec = float(h0.get("DEC_OBJ", np.nan))
            teff = float(h0.get("TEFF", np.nan)) if h0.get("TEFF") is not None else np.nan
            r_star = float(h0.get("RADIUS", np.nan)) if h0.get("RADIUS") is not None else np.nan

            data = hdul[1].data
            time_all = np.asarray(data["TIME"], dtype=float)
            pdcsap = np.asarray(data["PDCSAP_FLUX"], dtype=float)
            sap = np.asarray(data["SAP_FLUX"], dtype=float)
            bkg = np.asarray(data["SAP_BKG"], dtype=float)
            qual = np.asarray(data["QUALITY"], dtype=np.int32)
    except Exception:
        return {"status": "dl_error"}

    good = np.isfinite(time_all) & np.isfinite(pdcsap) & (pdcsap > 0) & (qual == 0)
    if np.sum(good) < 500:
        return {"status": "short_lc"}

    time_c = time_all[good]
    pdc_c = pdcsap[good]
    sap_c = sap[good]
    bkg_c = bkg[good]

    order = np.argsort(time_c)
    time_c = time_c[order]
    pdc_c = pdc_c[order]
    sap_c = sap_c[order]
    bkg_c = bkg_c[order]

    bad_edges = build_bad_edge_times(time_all, qual, time_c)
    flux_det = detrend_lightcurve(time_c, pdc_c)

    hit = search_single_transit(time_c, flux_det, sap_c, bkg_c, bad_edges)
    if hit is None:
        return {"status": "no_transit"}

    # Stellar -> Planet radius sanity check
    rp_re = float(math.sqrt(hit["depth"]) * r_star * 109.076) if (np.isfinite(r_star) and r_star > 0) else np.nan
    if np.isfinite(rp_re) and rp_re > MAX_RP_REARTH:
        return {"status": "too_large_rp"}

    # Harvard SIMBAD EB/SB exclusion
    simbad_clean, simbad_otype = check_simbad(ra, dec)
    if not simbad_clean:
        return {"status": "simbad_eb"}

    # Inline TPF Out-minus-In centroid check (< 0.5 px)
    tpf = check_tpf_centroid(url, hit["t0_btjd"], hit["duration_hr"])
    if tpf is None:
        return {"status": "tpf_error"}
    if tpf["tpf_centroid_px"] >= TPF_CENTROID_MAX_PX or tpf["tpf_diff_snr"] < 3.0:
        return {"status": "tpf_centroid_fail"}

    hit.update(tpf)
    hit.update({
        "status": "vetted",
        "tic_id": tic_id,
        "sector": sector,
        "tmag": float(tmag),
        "ra": ra,
        "dec": dec,
        "teff": teff,
        "r_star_rsun": r_star,
        "rp_rearth": rp_re,
        "crowdsap": float(crowdsap),
        "simbad_otype": simbad_otype,
        "lc_url": url,
    })
    return hit


# ---------------------------------------------------------------------------
# 7. 4-Panel Diagnostic Plotter
# ---------------------------------------------------------------------------
def make_4panel_plot(cand: dict) -> Path:
    tic = cand["tic_id"]
    sec = cand["sector"]
    out_path = PLOTS_DIR / f"TIC_{tic}_S{sec}.png"

    t0 = cand["t0_btjd"]
    dur_hr = cand["duration_hr"]
    t14 = dur_hr / 24.0
    depth = cand["depth"]
    tau_frac = cand["tau_frac"]
    c0 = cand["c0"]

    fig, axes = plt.subplots(2, 2, figsize=(13, 9), dpi=130)
    rp_str = f"{cand['rp_rearth']:.1f} Re" if np.isfinite(cand["rp_rearth"]) else "Rp=?"
    rstar_str = f"{cand['r_star_rsun']:.2f} Rsun" if np.isfinite(cand["r_star_rsun"]) else "R*=?"
    fig.suptitle(
        f"TIC {tic} (Sector {sec}) | Tmag={cand['tmag']:.2f} | {rstar_str} -> {rp_str} | "
        f"Depth={cand['depth_ppm']:.0f} ppm, Dur={dur_hr:.2f} hr, SNR={cand['snr']:.1f}, "
        f"TPF={cand['tpf_centroid_px']:.2f} px",
        fontsize=11,
        fontweight="bold",
    )

    # Panel 1: Full-sector detrended LC
    ax = axes[0, 0]
    tf = cand["_time_full"]
    ff = cand["_flux_full"]
    ax.plot(tf, ff, ".", color="#444444", ms=1.2, alpha=0.45, rasterized=True)
    ax.axvspan(t0 - 0.5 * t14, t0 + 0.5 * t14, color="#d62728", alpha=0.25, label="Single Transit")
    ax.set_title(f"Full Sector {sec} Detrended PDCSAP (CROWDSAP={cand['crowdsap']:.3f})")
    ax.set_xlabel("Time (BTJD)")
    ax.set_ylabel("Normalized Flux")
    ax.set_ylim(1.0 - max(2.2 * depth, 0.008), 1.0 + max(1.2 * depth, 0.006))
    ax.legend(loc="lower right", fontsize=8)
    ax.grid(alpha=0.25)

    # Panel 2: Zoomed Transit + Trapezoid Model + SAP overlay
    ax = axes[0, 1]
    t_w = (cand["_t_w"] - t0) * 24.0
    f_w = cand["_f_w"]
    sap_w = cand["_sap_norm_w"]
    ax.plot(t_w, f_w, ".", color="#888888", ms=2.5, alpha=0.45, label="PDCSAP 2-min")

    # 20-min binned PDCSAP & SAP
    bin_hr = 20.0 / 60.0
    b_edges = np.arange(t_w.min(), t_w.max() + bin_hr, bin_hr)
    bx, by_pdc, by_sap = [], [], []
    for i in range(len(b_edges) - 1):
        m = (t_w >= b_edges[i]) & (t_w < b_edges[i + 1])
        if np.sum(m) >= 3:
            bx.append(0.5 * (b_edges[i] + b_edges[i + 1]))
            by_pdc.append(np.nanmedian(f_w[m]))
            by_sap.append(np.nanmedian(sap_w[m]))
    ax.plot(bx, by_pdc, "o", color="#1f77b4", ms=4.5, label="PDCSAP 20-min bin")
    ax.plot(bx, by_sap, "s", color="#2ca02c", ms=3.5, alpha=0.75, label=f"SAP bin (ratio={cand['sap_pdc_ratio']:.2f})")

    t_mod = np.linspace(cand["_t_w"].min(), cand["_t_w"].max(), 400)
    f_mod = trapezoid_model(t_mod, t0, depth, t14, tau_frac, c0)
    ax.plot((t_mod - t0) * 24.0, f_mod, "-", color="#d62728", lw=2.0, label=f"Trapezoid (tau/T={tau_frac:.2f})")
    ax.set_title(f"Transit Zoom | t0={t0:.4f} BTJD | P_min>{cand['p_min_obs_d']:.1f} d")
    ax.set_xlabel("Time from Mid-Transit (hours)")
    ax.set_ylabel("Normalized Flux")
    ax.legend(loc="lower right", fontsize=7.5)
    ax.grid(alpha=0.25)

    # Panel 3: Local Background Flux (SAP_BKG)
    ax = axes[1, 0]
    bkg_w = cand["_bkg_w"]
    ax.plot(t_w, bkg_w, ".", color="#9467bd", ms=2.2, alpha=0.6)
    ax.axvspan(-0.5 * dur_hr, 0.5 * dur_hr, color="#d62728", alpha=0.15)
    ax.set_title(f"Background Flux (SAP_BKG) | bkg_sig = {cand['bkg_sig']:+.2f}")
    ax.set_xlabel("Time from Mid-Transit (hours)")
    ax.set_ylabel("SAP_BKG (e-/s)")
    ax.grid(alpha=0.25)

    # Panel 4: TPF Out-minus-In Difference Image
    ax = axes[1, 1]
    diff_img = cand["_diff_img"]
    ap_mask = cand["_ap_mask"]
    im = ax.imshow(diff_img, origin="lower", cmap="viridis", aspect="equal")
    plt.colorbar(im, ax=ax, fraction=0.046, pad=0.04, label="OOT - IN Flux (e-/s)")
    # Outline aperture pixels
    ys, xs = np.where(ap_mask)
    for y_p, x_p in zip(ys, xs):
        rect = plt.Rectangle((x_p - 0.5, y_p - 0.5), 1, 1, fill=False, edgecolor="white", lw=1.2)
        ax.add_patch(rect)
    ax.plot(cand["x_oot"], cand["y_oot"], "+", color="cyan", ms=12, mew=2.2, label="OOT Target Centroid")
    ax.plot(cand["x_diff"], cand["y_diff"], "x", color="red", ms=10, mew=2.2, label="Diff Image Centroid")
    ax.set_title(
        f"TPF Out-minus-In | shift={cand['tpf_centroid_px']:.3f} px | diff_SNR={cand['tpf_diff_snr']:.1f}"
    )
    ax.set_xlabel("TPF Column (px)")
    ax.set_ylabel("TPF Row (px)")
    ax.legend(loc="upper right", fontsize=8)

    fig.tight_layout(rect=[0, 0.01, 1, 0.95])
    fig.savefig(out_path)
    plt.close(fig)
    return out_path


# ---------------------------------------------------------------------------
# 8. Main Pipeline
# ---------------------------------------------------------------------------
def main():
    t_start_all = time.time()
    print("=== Angle 2: TESS Long-Period Single-Transit Exoplanet Hunt (Sectors 75-80) ===", flush=True)

    known_tics = fetch_known_tics()
    rng = np.random.default_rng(RNG_SEED)

    stats = {
        "sectors": SECTORS,
        "excluded_toi_ctoi_count": len(known_tics),
        "total_urls_found": 0,
        "total_downloaded": 0,
        "bright_scanned": 0,
        "faint_skipped": 0,
        "crowded_skipped": 0,
        "dl_errors": 0,
        "short_lc": 0,
        "no_transit": 0,
        "too_large_rp": 0,
        "simbad_eb": 0,
        "tpf_error": 0,
        "tpf_centroid_fail": 0,
        "vetted_count": 0,
        "per_sector": {},
    }

    vetted: list[dict] = []
    seen_tics_global: set[int] = set()

    for sector in SECTORS:
        sec_t0 = time.time()
        entries = fetch_sector_urls(sector)
        stats["total_urls_found"] += len(entries)
        if not entries:
            continue

        # Exclude known TOIs/cTOIs and already-scanned TICs
        fresh = [(tic, u) for tic, u in entries if tic not in known_tics and tic not in seen_tics_global]
        rng.shuffle(fresh)
        batch = fresh[:MAX_DOWNLOADS_PER_SECTOR]
        print(
            f"\n[Sector {sector}] {len(entries):,} total LCs -> {len(fresh):,} fresh non-TOI/cTOI "
            f"-> scanning up to {len(batch):,} (target {TARGET_BRIGHT_PER_SECTOR} bright Tmag<{TMAG_MAX})",
            flush=True,
        )

        sec_bright = 0
        sec_dl = 0
        sec_vetted = 0

        with ThreadPoolExecutor(max_workers=MAX_WORKERS) as ex:
            # Submit in chunks of 80 so we can stop early once TARGET_BRIGHT_PER_SECTOR is reached
            idx = 0
            chunk_size = 80
            while idx < len(batch) and sec_bright < TARGET_BRIGHT_PER_SECTOR:
                chunk = batch[idx : idx + chunk_size]
                idx += chunk_size
                futures = {ex.submit(process_target, sector, tic, u): tic for tic, u in chunk}
                for fut in as_completed(futures):
                    tic = futures[fut]
                    seen_tics_global.add(tic)
                    sec_dl += 1
                    stats["total_downloaded"] += 1
                    try:
                        res = fut.result()
                    except Exception:
                        stats["dl_errors"] += 1
                        continue

                    st = res.get("status", "dl_error")
                    if st == "faint":
                        stats["faint_skipped"] += 1
                    elif st == "dl_error":
                        stats["dl_errors"] += 1
                    elif st == "crowded":
                        sec_bright += 1
                        stats["bright_scanned"] += 1
                        stats["crowded_skipped"] += 1
                    elif st == "short_lc":
                        sec_bright += 1
                        stats["bright_scanned"] += 1
                        stats["short_lc"] += 1
                    elif st == "no_transit":
                        sec_bright += 1
                        stats["bright_scanned"] += 1
                        stats["no_transit"] += 1
                    elif st == "too_large_rp":
                        sec_bright += 1
                        stats["bright_scanned"] += 1
                        stats["too_large_rp"] += 1
                    elif st == "simbad_eb":
                        sec_bright += 1
                        stats["bright_scanned"] += 1
                        stats["simbad_eb"] += 1
                    elif st == "tpf_error":
                        sec_bright += 1
                        stats["bright_scanned"] += 1
                        stats["tpf_error"] += 1
                    elif st == "tpf_centroid_fail":
                        sec_bright += 1
                        stats["bright_scanned"] += 1
                        stats["tpf_centroid_fail"] += 1
                    elif st == "vetted":
                        sec_bright += 1
                        sec_vetted += 1
                        stats["bright_scanned"] += 1
                        stats["vetted_count"] += 1
                        plot_path = make_4panel_plot(res)
                        res["plot_path"] = str(plot_path)
                        # Drop heavy arrays before storing in vetted list
                        clean_row = {k: v for k, v in res.items() if not k.startswith("_") and k != "status"}
                        vetted.append(clean_row)
                        print(
                            f"  [VETTED!] TIC {res['tic_id']} (S{sector}) | Tmag={res['tmag']:.2f} | "
                            f"depth={res['depth_ppm']:.0f} ppm | dur={res['duration_hr']:.2f} hr | "
                            f"SNR={res['snr']:.1f} | Rp={res['rp_rearth']:.1f} Re | "
                            f"TPF={res['tpf_centroid_px']:.3f} px | SIMBAD={res['simbad_otype']}",
                            flush=True,
                        )

                if sec_dl % 160 == 0 or sec_bright >= TARGET_BRIGHT_PER_SECTOR:
                    print(
                        f"  [S{sector} progress] downloaded={sec_dl}, bright={sec_bright}/{TARGET_BRIGHT_PER_SECTOR}, "
                        f"vetted_so_far={sec_vetted} ({time.time() - sec_t0:.0f}s)",
                        flush=True,
                    )

        stats["per_sector"][str(sector)] = {
            "downloaded": sec_dl,
            "bright_scanned": sec_bright,
            "vetted": sec_vetted,
            "elapsed_s": round(time.time() - sec_t0, 1),
        }

    # Save CSV
    csv_cols = [
        "tic_id", "sector", "tmag", "ra", "dec", "teff", "r_star_rsun",
        "t0_btjd", "duration_hr", "depth_ppm", "tau_frac", "snr", "snr_red",
        "rp_rearth", "p_min_obs_d", "crowdsap", "bkg_sig", "sap_pdc_ratio",
        "sym_asym", "oot_step", "tpf_centroid_px", "tpf_diff_snr",
        "simbad_otype", "plot_path", "lc_url",
    ]
    out_csv = OUT_DIR / "vetted_single_transits.csv"
    if vetted:
        df_out = pd.DataFrame(vetted)
        for c in csv_cols:
            if c not in df_out.columns:
                df_out[c] = np.nan
        df_out = df_out[csv_cols].sort_values(by=["snr", "tpf_centroid_px"], ascending=[False, True])
    else:
        df_out = pd.DataFrame(columns=csv_cols)
    df_out.to_csv(out_csv, index=False)

    stats["elapsed_total_s"] = round(time.time() - t_start_all, 1)
    summary_path = OUT_DIR / "scan_summary.json"
    summary_path.write_text(json.dumps(stats, indent=2))

    print("\n=== SCAN COMPLETE ===", flush=True)
    print(json.dumps(stats, indent=2), flush=True)
    print(f"Saved {len(df_out)} vetted single-transit candidates to {out_csv}", flush=True)


if __name__ == "__main__":
    main()
