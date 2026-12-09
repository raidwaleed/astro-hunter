#!/usr/bin/env python3
"""
TESS Sectors 91 & 92 Exoplanet Transit Scanner — Round 2 (Hardened)
Scans 3,000 FRESH non-TOI/cTOI 2-min SPOC targets (skipping all Round-1 TICs).

Embedded Round-1 Verifier Filters:
1. SAP_BKG asteroid / scattered-light filter: |bkg_sig| < 6.0 & peak_bkg_sig < 6.0 during transit
2. SAP_FLUX confirmation: dip must exist in raw SAP (sap_depth_sig >= 5.0 & sap_depth/pdc_depth >= 0.40)
3. Edge / gap / OOT step / rotation filters:
   - edge_dist >= 18 hr (0.75 d)
   - min_gap_dist >= 12 hr (0.50 d) from any gap > 1 hr (0.04 d)
   - |oot_step| < 0.35 * depth
   - Raw trend amplitude < 1.5% (rejects strong rotational variables)
4. Centroid shift filter: mom_dr_sig < 4.0 (MOM_CENTR1 & MOM_CENTR2)
5. FGKM dwarf host filter: finite Teff < 6800 K, finite R* < 2.2 Rsun
6. Depth 0.05%-3.0%, Rp < 22 R_earth, U-shape (V <= 1.55), symmetry, box-averaged upward-spike rejection,
   and multi-transit odd/even + phase-0.5 secondary eclipse rejection.
7. Inline multi-sector check (S91+S92), BLS refinement, Harvard SIMBAD TAP + ESA Gaia DR3 TAP check,
   and 4-panel diagnostic PNGs (PDCSAP, SAP, SAP_BKG, Centroids) in round2/.
"""

import os
import re
import json
import time
import warnings
from io import BytesIO, StringIO
from concurrent.futures import ThreadPoolExecutor, as_completed

warnings.filterwarnings("ignore")

import numpy as np
import pandas as pd
import requests
from requests.adapters import HTTPAdapter
from astropy.io import fits
from astropy.timeseries import BoxLeastSquares
from scipy.signal import savgol_filter
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

BASE_DIR = "/Users/a2251/.gemini/antigravity/scratch/astro-hunter/swarm_tess_planets"
OUT_DIR = os.path.join(BASE_DIR, "round2")
PLOT_DIR = os.path.join(OUT_DIR, "plots")
os.makedirs(PLOT_DIR, exist_ok=True)

SIMBAD_TAP = "https://simbad.harvard.edu/simbad/sim-tap/sync"
GAIA_ESA_TAP = "https://gea.esac.esa.int/tap-server/tap/sync"


def make_session(pool_size=36):
    sess = requests.Session()
    adapter = HTTPAdapter(pool_connections=pool_size, pool_maxsize=pool_size, max_retries=2)
    sess.mount("https://", adapter)
    sess.mount("http://", adapter)
    return sess


def _flt(val):
    try:
        return float(val) if val is not None else np.nan
    except (TypeError, ValueError):
        return np.nan


def fetch_known_exofop_tics(sess):
    print("[1/5] Fetching known TOI and cTOI lists from ExoFOP-TESS...", flush=True)
    known_tics = set()
    for name, url in [
        ("TOI", "https://exofop.ipac.caltech.edu/tess/download_toi.php?sort=toi&output=csv"),
        ("cTOI", "https://exofop.ipac.caltech.edu/tess/download_ctoi.php?sort=ctoi&output=csv"),
    ]:
        # Fail closed: without this list, known TOIs crowd uncatalogued signals out of the shortlist.
        cache_p = os.path.join(OUT_DIR, f"exofop_{name.lower()}_cache.csv")
        tics, src, last_err = None, "", None
        if os.path.exists(cache_p) and (time.time() - os.path.getmtime(cache_p)) < 7 * 86400:
            try:
                df = pd.read_csv(cache_p)
                tic_col = next((c for c in df.columns if "TIC" in c.upper()), None)
                cached = set(pd.to_numeric(df[tic_col], errors="coerce").dropna().astype(int)) if tic_col else set()
                if len(cached) >= 1000:
                    tics, src = cached, f"cache {cache_p}"
            except Exception as e:
                last_err = e
        if tics is None:
            for attempt in range(3):
                try:
                    r = sess.get(url, timeout=(15, 120))
                    r.raise_for_status()
                    df = pd.read_csv(StringIO(r.text))
                    tic_col = next((c for c in df.columns if "TIC" in c.upper()), None)
                    got = set(pd.to_numeric(df[tic_col], errors="coerce").dropna().astype(int)) if tic_col else set()
                    if len(got) >= 1000:
                        tics, src = got, "network"
                        try:
                            os.makedirs(OUT_DIR, exist_ok=True)
                            df.to_csv(cache_p, index=False)
                        except OSError:
                            pass
                        break
                    last_err = f"only {len(got)} TICs (truncated?)"
                except Exception as e:
                    last_err = e
                time.sleep(5 * (attempt + 1))
        if tics is None:
            raise RuntimeError(f"could not load the ExoFOP {name} list ({last_err}); refusing to run without it")
        known_tics.update(tics)
        print(f"    Loaded {len(tics)} {name} TIC IDs ({src}).", flush=True)
    known_tics.add(419729543)
    print(f"    Total excluded TOI/cTOI TICs: {len(known_tics)}", flush=True)
    return known_tics


def get_round1_tics(idx91, idx92, known_tics):
    """Reconstruct exact Round-1 scanned TICs so Round 2 has 0 overlap."""
    r1_tics = set()
    filt91 = [(tic, furl, 91) for tic, furl in idx91.items() if tic not in known_tics]
    filt92 = [(tic, furl, 92) for tic, furl in idx92.items() if tic not in known_tics]
    rng = np.random.default_rng(91922026)
    sel91_idx = rng.choice(len(filt91), size=min(1100, len(filt91)), replace=False)
    sel92_idx = rng.choice(len(filt92), size=min(1100, len(filt92)), replace=False)
    for i in sel91_idx:
        r1_tics.add(filt91[i][0])
    for i in sel92_idx:
        r1_tics.add(filt92[i][0])
    # Also add any TICs from stage1_planet_hits.csv just in case
    s1_csv = os.path.join(BASE_DIR, "stage1_planet_hits.csv")
    if os.path.exists(s1_csv):
        try:
            df1 = pd.read_csv(s1_csv)
            r1_tics.update(df1["tic"].dropna().astype(int).tolist())
        except Exception:
            pass
    return r1_tics


def select_fresh_targets(sess, known_tics, n_per_sector=1500):
    print("[2/5] Loading Sectors 91 & 92 indices and selecting 3,000 FRESH targets...", flush=True)
    idx_path = os.path.join(BASE_DIR, "sector_91_92_index.json")
    if os.path.exists(idx_path):
        with open(idx_path) as f:
            raw = json.load(f)
        idx91 = {int(k): v for k, v in raw["91"].items()}
        idx92 = {int(k): v for k, v in raw["92"].items()}
    else:
        idx91, idx92 = {}, {}
        for sec, d in [(91, idx91), (92, idx92)]:
            url = f"https://archive.stsci.edu/missions/tess/download_scripts/sector/tesscurl_sector_{sec}_lc.sh"
            r = sess.get(url, timeout=30)
            r.raise_for_status()
            for furl, tic_str in re.findall(r"(https://\S+tess\d+-s\d+-(\d+)-\d+-[a-z]_lc\.fits)", r.text):
                d[int(tic_str)] = furl

    r1_tics = get_round1_tics(idx91, idx92, known_tics)
    exclude = known_tics | r1_tics

    filt91 = [(tic, furl, 91) for tic, furl in idx91.items() if tic not in exclude]
    filt92 = [(tic, furl, 92) for tic, furl in idx92.items() if tic not in exclude]
    print(
        f"    Excluded {len(r1_tics)} Round-1 TICs. Fresh pool: S91={len(filt91)}, S92={len(filt92)}",
        flush=True,
    )

    rng = np.random.default_rng(20260202)
    sel91_idx = rng.choice(len(filt91), size=min(n_per_sector, len(filt91)), replace=False)
    sel92_idx = rng.choice(len(filt92), size=min(n_per_sector, len(filt92)), replace=False)

    targets = [filt91[i] for i in sel91_idx] + [filt92[i] for i in sel92_idx]
    print(f"    Selected {len(targets)} FRESH target-sector light curves (1500 S91 + 1500 S92).", flush=True)
    return targets, idx91, idx92


def detrend_2pass(t, f):
    f_norm = f / np.median(f)
    win = min(1301, (len(f_norm) // 3) | 1)
    if win >= 51:
        trend1 = savgol_filter(f_norm, window_length=win, polyorder=2)
        res1 = f_norm / trend1
        s1 = 1.4826 * np.median(np.abs(res1 - np.median(res1)))
        if s1 > 0:
            dip_mask = res1 < (1.0 - 3.5 * s1)
            if np.any(dip_mask) and np.sum(~dip_mask) > win:
                f_interp = np.interp(t, t[~dip_mask], f_norm[~dip_mask])
                trend = savgol_filter(f_interp, window_length=win, polyorder=2)
            else:
                trend = trend1
        else:
            trend = trend1
        flux = f_norm / trend
        trend_amp = float(np.percentile(trend, 98) - np.percentile(trend, 2))
    else:
        flux = f_norm
        trend_amp = 0.0
    return flux, trend_amp


def find_dip_peaks(t, depth_series, bad, min_depth, min_sep_days=0.45):
    ds = depth_series.copy()
    ds[bad] = -1.0
    peaks = []
    while True:
        idx = int(np.argmax(ds))
        val = float(ds[idx])
        if val < min_depth:
            break
        peaks.append((idx, float(t[idx]), val))
        ds[np.abs(t - t[idx]) < min_sep_days] = -1.0
        if len(peaks) >= 40:
            break
    peaks.sort(key=lambda x: x[1])
    return peaks


def compute_dip_diagnostics(t, pdc_flux, sap_flux, bkg, c1, c2, dip_times, dur_days, gap_times):
    """Compute all Round-1 verifier metrics across the candidate dip(s)."""
    hw = 0.5 * dur_days
    in_tr = np.zeros(len(t), dtype=bool)
    oot = np.zeros(len(t), dtype=bool)
    for bt in dip_times:
        in_tr |= np.abs(t - bt) <= hw
        oot |= (np.abs(t - bt) > 1.2 * dur_days) & (np.abs(t - bt) <= max(0.8, 3.5 * dur_days))
    oot &= ~in_tr

    # 1) Edge distance and gap distance (minimum across all dips)
    edge_dist_hr = min(min(bt - t[0], t[-1] - bt) for bt in dip_times) * 24.0
    if len(gap_times) > 0:
        min_gap_dist_hr = min(float(np.min(np.abs(gap_times - bt))) for bt in dip_times) * 24.0
    else:
        min_gap_dist_hr = 999.0

    # 2) OOT step before vs after primary dip
    bt0 = dip_times[0]
    m_pre = (t >= bt0 - max(0.7, 3.0 * dur_days)) & (t < bt0 - 1.2 * dur_days)
    m_post = (t > bt0 + 1.2 * dur_days) & (t <= bt0 + max(0.7, 3.0 * dur_days))
    if np.sum(m_pre) >= 15 and np.sum(m_post) >= 15:
        oot_step = float(np.median(pdc_flux[m_post]) - np.median(pdc_flux[m_pre]))
    else:
        oot_step = np.nan

    # 3) SAP_FLUX confirmation (local linear/median baseline)
    valid_sap = np.isfinite(sap_flux)
    in_s = in_tr & valid_sap
    oot_s = oot & valid_sap
    if np.sum(in_s) >= 10 and np.sum(oot_s) >= 30:
        sap_med_oot = float(np.median(sap_flux[oot_s]))
        sap_sig_oot = 1.4826 * float(np.median(np.abs(sap_flux[oot_s] - sap_med_oot)))
        sap_depth = float(sap_med_oot - np.mean(sap_flux[in_s]))
        sap_depth_sig = sap_depth / (sap_sig_oot / np.sqrt(np.sum(in_s))) if sap_sig_oot > 0 else 0.0
    else:
        sap_depth, sap_depth_sig = np.nan, np.nan

    # 4) SAP_BKG asteroid / scattered-light spike check
    valid_bkg = np.isfinite(bkg)
    in_b = in_tr & valid_bkg
    oot_b = oot & valid_bkg
    if np.sum(in_b) >= 10 and np.sum(oot_b) >= 30:
        bkg_med_oot = float(np.median(bkg[oot_b]))
        bkg_sig_oot = 1.4826 * float(np.median(np.abs(bkg[oot_b] - bkg_med_oot)))
        bkg_shift = float(np.median(bkg[in_b]) - bkg_med_oot)
        bkg_sig = bkg_shift / (bkg_sig_oot / np.sqrt(np.sum(in_b))) if bkg_sig_oot > 0 else 0.0
        # Also check 95th percentile binned peak in SAP_BKG during transit (catches brief asteroid crossing)
        bkg_peak_sig = float(np.percentile(bkg[in_b], 95) - bkg_med_oot) / bkg_sig_oot if bkg_sig_oot > 0 else 0.0
    else:
        bkg_shift, bkg_sig, bkg_peak_sig = np.nan, np.nan, np.nan

    # 5) Pixel centroid shift (MOM_CENTR1, MOM_CENTR2)
    valid_c = np.isfinite(c1) & np.isfinite(c2)
    in_c = in_tr & valid_c
    oot_c = oot & valid_c
    if np.sum(in_c) >= 10 and np.sum(oot_c) >= 30:
        dc1 = float(np.median(c1[in_c]) - np.median(c1[oot_c]))
        dc2 = float(np.median(c2[in_c]) - np.median(c2[oot_c]))
        s1 = 1.4826 * float(np.median(np.abs(c1[oot_c] - np.median(c1[oot_c])))) / np.sqrt(np.sum(in_c))
        s2 = 1.4826 * float(np.median(np.abs(c2[oot_c] - np.median(c2[oot_c])))) / np.sqrt(np.sum(in_c))
        mom_dr_px = float(np.hypot(dc1, dc2))
        mom_dr_sig = float(np.hypot(dc1 / s1, dc2 / s2)) if (s1 > 0 and s2 > 0) else np.nan
    else:
        mom_dr_px, mom_dr_sig = np.nan, np.nan

    return {
        "edge_dist_hr": edge_dist_hr,
        "min_gap_dist_hr": min_gap_dist_hr,
        "oot_step": oot_step,
        "sap_depth": sap_depth,
        "sap_depth_sig": sap_depth_sig,
        "bkg_shift": bkg_shift,
        "bkg_sig": bkg_sig,
        "bkg_peak_sig": bkg_peak_sig,
        "mom_dr_px": mom_dr_px,
        "mom_dr_sig": mom_dr_sig,
    }


def scan_one_target(sess, args):
    tic, furl, sector = args
    try:
        r = sess.get(furl, timeout=25)
        if r.status_code != 200:
            return None
        with fits.open(BytesIO(r.content)) as hdul:
            hdr = hdul[0].header
            hdr1 = hdul[1].header
            data = hdul[1].data
            tmag = _flt(hdr.get("TESSMAG"))
            teff = _flt(hdr.get("TEFF"))
            rad = _flt(hdr.get("RADIUS"))
            ra = _flt(hdr.get("RA_OBJ"))
            dec = _flt(hdr.get("DEC_OBJ"))
            crowdsap = _flt(hdr1.get("CROWDSAP"))

            # (5) Strict FGKM dwarf host filter: FINITE Teff < 6800 K and FINITE R* < 2.2 Rsun
            if not (np.isfinite(teff) and teff < 6800.0):
                return None
            if not (np.isfinite(rad) and rad < 2.2):
                return None

            cols = data.columns.names
            t = np.array(data["TIME"], dtype=float)
            pdc = np.array(data["PDCSAP_FLUX"], dtype=float)
            sap = np.array(data["SAP_FLUX"], dtype=float) if "SAP_FLUX" in cols else np.full_like(t, np.nan)
            bkg = np.array(data["SAP_BKG"], dtype=float) if "SAP_BKG" in cols else np.full_like(t, np.nan)
            q = np.array(data["QUALITY"], dtype=int)
            c1 = np.array(data["MOM_CENTR1"], dtype=float) if "MOM_CENTR1" in cols else np.full_like(t, np.nan)
            c2 = np.array(data["MOM_CENTR2"], dtype=float) if "MOM_CENTR2" in cols else np.full_like(t, np.nan)
    except Exception:
        return None

    good = np.isfinite(t) & np.isfinite(pdc) & np.isfinite(sap) & (q == 0) & (pdc > 0) & (sap > 0)
    t, pdc, sap, bkg, c1, c2 = t[good], pdc[good], sap[good], bkg[good], c1[good], c2[good]
    if len(t) < 4000:
        return None

    flux, trend_amp = detrend_2pass(t, pdc)
    # Reject strong rotational / pulsating variables (like TIC 440868439)
    if trend_amp > 0.015:
        return None
    sap_flux, _ = detrend_2pass(t, sap)

    med = np.median(flux)
    sigma = 1.4826 * np.median(np.abs(flux - med))
    if sigma <= 0 or sigma > 0.0020 or not np.isfinite(sigma):
        return None

    # Strict edge >= 18 hr (0.75 d) & gap >= 12 hr (0.50 d) from any gap > 1 hr (0.04 d)
    dt = np.diff(t)
    gap_idx = np.where(dt > 0.04)[0]
    gap_times = np.concatenate([t[gap_idx], t[gap_idx + 1]]) if len(gap_idx) > 0 else np.array([])
    bad = np.zeros(len(t), dtype=bool)
    bad[t < t[0] + 0.75] = True
    bad[t > t[-1] - 0.75] = True
    for gi in gap_idx:
        bad[(t > t[gi] - 0.50) & (t < t[gi + 1] + 0.50)] = True

    best = None
    for dur_hrs, n_pts in [(1.5, 45), (2.5, 75), (4.0, 120), (6.0, 180), (8.0, 240)]:
        if len(flux) <= n_pts * 2:
            continue
        depth_series = np.convolve(1.0 - flux, np.ones(n_pts) / n_pts, mode="same")
        snr_series = depth_series / (sigma / np.sqrt(n_pts))
        snr_series[bad] = -999.0

        idx = int(np.argmax(snr_series))
        depth = float(depth_series[idx])
        if not (0.0005 <= depth <= 0.030):
            continue

        # Planetary radius check (Rp < 22 R_earth ~ 2.0 R_Jup)
        rp_rearth = float(rad * np.sqrt(depth) * 109.076)
        if rp_rearth > 22.0:
            continue

        half = n_pts // 2
        lo, hi = max(0, idx - half), min(len(flux), idx + half)
        win_t = t[lo:hi]
        win_f = flux[lo:hi]
        dur_days = dur_hrs / 24.0
        if len(win_t) < n_pts * 0.85 or (win_t[-1] - win_t[0]) > dur_days * 1.25:
            continue

        # Symmetry check
        mid = len(win_f) // 2
        d_left = float(1.0 - np.mean(win_f[:mid]))
        d_right = float(1.0 - np.mean(win_f[mid:]))
        if d_left <= 0 or d_right <= 0 or max(d_left, d_right) / min(d_left, d_right) > 1.80:
            continue

        # Local OOT stability
        oot_mask = ((t > t[idx] - 1.5) & (t < t[idx] - dur_days)) | (
            (t > t[idx] + dur_days) & (t < t[idx] + 1.5)
        )
        if np.sum(oot_mask) < 100:
            continue
        oot_f = flux[oot_mask]
        oot_med = np.median(oot_f)
        oot_sigma = 1.4826 * np.median(np.abs(oot_f - oot_med))
        if oot_sigma <= 0 or oot_sigma > 0.0022:
            continue

        # Box-averaged upward-spike rejection
        near_mask = (~bad) & (t > t[idx] - 0.65) & (t < t[idx] + 0.65)
        max_up_binned = float(np.max(-depth_series[near_mask])) if np.any(near_mask) else 0.0
        if max_up_binned > 0.45 * depth:
            continue

        local_snr = depth / (oot_sigma / np.sqrt(n_pts))
        if local_snr < 9.5:
            continue

        # Global pulsator/rotator rejection
        p995_up_binned = float(np.percentile(-depth_series[~bad], 99.5))
        if p995_up_binned > 0.50 * depth:
            continue

        # U-shape vs V-shape ratio
        c_lo = max(0, idx - max(3, int(0.15 * n_pts)))
        c_hi = min(len(flux), idx + max(3, int(0.15 * n_pts)))
        d_center = float(1.0 - np.mean(flux[c_lo:c_hi]))
        v_ratio = d_center / depth if depth > 0 else 9.9
        if v_ratio > 1.55:
            continue

        # Multi-dip vs Single-transit classification
        peaks = find_dip_peaks(t, depth_series, bad, min_depth=0.55 * depth, min_sep_days=max(0.45, 2.5 * dur_days))
        n_dips = len(peaks)
        dip_times = [p[1] for p in peaks]
        period_est = np.nan
        odd_even_diff_frac = np.nan
        sec_depth_ratio = np.nan

        if n_dips >= 2:
            transit_type = "MULTI-TRANSIT"
            period_est = float(np.median(np.diff(dip_times)))
            dip_depths = [p[2] for p in peaks]
            odd_d = np.mean(dip_depths[0::2])
            even_d = np.mean(dip_depths[1::2])
            odd_even_diff_frac = abs(odd_d - even_d) / max(odd_d, even_d)
            if odd_even_diff_frac > 0.25:
                continue
            if period_est > 4.0 * dur_days:
                sec_times = [bt + 0.5 * period_est for bt in dip_times]
                sec_vals = []
                for st in sec_times:
                    m = (~bad) & (np.abs(t - st) < 0.25 * dur_days)
                    if np.any(m):
                        sec_vals.append(float(np.max(depth_series[m])))
                if sec_vals:
                    sec_depth_ratio = float(np.mean(sec_vals)) / depth
                    if sec_depth_ratio > 0.25 and (np.mean(sec_vals) / (oot_sigma / np.sqrt(n_pts))) > 3.5:
                        continue
        else:
            transit_type = "SINGLE-TRANSIT"
            if local_snr < 10.5:
                continue

        # === HARDENED ROUND-1 VERIFIER FILTERS ===
        diag = compute_dip_diagnostics(t, flux, sap_flux, bkg, c1, c2, dip_times, dur_days, gap_times)

        # (1) SAP_BKG asteroid / scattered-light filter: |bkg_sig| < 6.0 & peak < 6.0
        if not np.isfinite(diag["bkg_sig"]) or abs(diag["bkg_sig"]) >= 6.0:
            continue
        if np.isfinite(diag["bkg_peak_sig"]) and diag["bkg_peak_sig"] >= 6.0:
            continue

        # (2) SAP_FLUX confirmation: sap_depth_sig >= 5.0 and sap_depth / pdc_depth >= 0.40
        if not np.isfinite(diag["sap_depth_sig"]) or diag["sap_depth_sig"] < 5.0:
            continue
        sap_pdc_ratio = diag["sap_depth"] / depth if depth > 0 else 0.0
        if sap_pdc_ratio < 0.40:
            continue

        # (3) edge_dist >= 18 hr, min_gap_dist >= 12 hr, |oot_step| < 0.35 * depth
        if diag["edge_dist_hr"] < 18.0 or diag["min_gap_dist_hr"] < 12.0:
            continue
        if not np.isfinite(diag["oot_step"]) or abs(diag["oot_step"]) >= 0.35 * depth:
            continue

        # (4) Centroid shift mom_dr_sig < 4.0
        if not np.isfinite(diag["mom_dr_sig"]) or diag["mom_dr_sig"] >= 4.0:
            continue

        cand = {
            "tic": tic,
            "sector": sector,
            "ra": ra,
            "dec": dec,
            "tmag": tmag,
            "teff": teff,
            "radius_rsun": rad,
            "crowdsap": crowdsap,
            "transit_type": transit_type,
            "n_dips": n_dips,
            "btjd": float(t[idx]),
            "period_est_d": period_est,
            "duration_hr": dur_hrs,
            "depth_ppm": depth * 1e6,
            "sap_depth_ppm": diag["sap_depth"] * 1e6,
            "sap_pdc_ratio": sap_pdc_ratio,
            "sap_depth_sig": diag["sap_depth_sig"],
            "rp_rearth": rp_rearth,
            "local_snr": local_snr,
            "oot_sigma_ppm": oot_sigma * 1e6,
            "trend_amp_ppm": trend_amp * 1e6,
            "v_ratio": v_ratio,
            "odd_even_diff_frac": odd_even_diff_frac,
            "sec_depth_ratio": sec_depth_ratio,
            "edge_dist_hr": diag["edge_dist_hr"],
            "min_gap_dist_hr": diag["min_gap_dist_hr"],
            "oot_step_ppm": diag["oot_step"] * 1e6,
            "bkg_shift": diag["bkg_shift"],
            "bkg_sig": diag["bkg_sig"],
            "bkg_peak_sig": diag["bkg_peak_sig"],
            "mom_dr_px": diag["mom_dr_px"],
            "mom_dr_sig": diag["mom_dr_sig"],
            "furl": furl,
            "exofop_url": f"https://exofop.ipac.caltech.edu/tess/target.php?id={tic}",
            "_lc": (t, flux, sap_flux, bkg, c1, c2, bad),
        }
        if best is None or cand["local_snr"] > best["local_snr"]:
            best = cand

    return best


def query_simbad(sess, ra, dec, radius_arcsec=15.0):
    adql = (
        f"SELECT main_id, otype, "
        f"DISTANCE(POINT('ICRS', ra, dec), POINT('ICRS', {ra:.6f}, {dec:.6f}))*3600.0 AS sep_arcsec "
        f"FROM basic WHERE CONTAINS(POINT('ICRS', ra, dec), CIRCLE('ICRS', {ra:.6f}, {dec:.6f}, {radius_arcsec/3600.0:.6f})) = 1 "
        f"ORDER BY sep_arcsec ASC"
    )
    try:
        r = sess.post(SIMBAD_TAP, data={"REQUEST": "doQuery", "LANG": "ADQL", "FORMAT": "csv", "QUERY": adql}, timeout=20)
        r.raise_for_status()
        df = pd.read_csv(StringIO(r.text))
        if df.empty:
            return "NOT_IN_SIMBAD", ""
        row = df.iloc[0]
        return f"{row['main_id']} ({row['otype']}, {row['sep_arcsec']:.1f}\")", str(row["otype"])
    except Exception as e:
        return f"ERR:{str(e)[:25]}", ""


def query_gaia_dr3_esa(sess, ra, dec, radius_arcsec=42.0):
    adql = (
        f"SELECT source_id, ra, dec, phot_g_mean_mag, bp_rp, parallax, ruwe, "
        f"DISTANCE(POINT('ICRS', ra, dec), POINT('ICRS', {ra:.6f}, {dec:.6f}))*3600.0 AS sep_arcsec "
        f"FROM gaiadr3.gaia_source "
        f"WHERE 1=CONTAINS(POINT('ICRS', ra, dec), CIRCLE('ICRS', {ra:.6f}, {dec:.6f}, {radius_arcsec/3600.0:.6f})) "
        f"ORDER BY sep_arcsec ASC"
    )
    try:
        r = sess.post(GAIA_ESA_TAP, data={"REQUEST": "doQuery", "LANG": "ADQL", "FORMAT": "csv", "QUERY": adql}, timeout=25)
        r.raise_for_status()
        df = pd.read_csv(StringIO(r.text))
        if df.empty:
            return np.nan, np.nan, 0, "NONE"
        prim = df.iloc[0]
        g_prim = float(prim["phot_g_mean_mag"]) if np.isfinite(prim["phot_g_mean_mag"]) else np.nan
        ruwe = float(prim["ruwe"]) if np.isfinite(prim["ruwe"]) else np.nan
        nb = df.iloc[1:].copy()
        if nb.empty:
            return ruwe, g_prim, 0, "NONE"
        nb["dG"] = nb["phot_g_mean_mag"] - g_prim
        bright = nb[nb["dG"] < 4.0]
        if len(bright) > 0:
            w = bright.sort_values("dG").iloc[0]
            return ruwe, g_prim, len(bright), f"sep={w['sep_arcsec']:.1f}\", dG={w['dG']:+.2f}"
        return ruwe, g_prim, 0, f"faintest sep={nb.iloc[0]['sep_arcsec']:.1f}\", dG={nb.iloc[0]['dG']:+.2f}"
    except Exception as e:
        return np.nan, np.nan, -1, f"ERR:{str(e)[:25]}"


def make_4panel_plot(cand, out_path):
    t, pdc, sap, bkg, c1, c2, bad = cand["_lc"]
    t_c = t[~bad]
    pdc_c, sap_c, bkg_c = pdc[~bad], sap[~bad], bkg[~bad]
    c1_c = c1[~bad] - np.nanmedian(c1[~bad])
    c2_c = c2[~bad] - np.nanmedian(c2[~bad])

    tic = cand["tic"]
    ttype = cand["transit_type"]
    p_d = cand.get("bls_period_d", cand["period_est_d"])
    t0 = cand.get("bls_epoch_btjd", cand["btjd"])
    dur_hr = cand.get("bls_duration_hr", cand["duration_hr"])
    win_hr = max(8.0, 4.0 * dur_hr)

    fig, axes = plt.subplots(2, 2, figsize=(13.5, 8.8))
    p_label = f"P={p_d:.5f}d" if (ttype == "MULTI-TRANSIT" and np.isfinite(p_d)) else "SINGLE-TRANSIT"
    fig.suptitle(
        f"TIC {tic} [S{cand['sector']}, {p_label}] | RA={cand['ra']:.4f}, Dec={cand['dec']:.4f} | "
        f"Tmag={cand['tmag']:.2f}, Teff={cand['teff']:.0f}K, R*={cand['radius_rsun']:.2f}Rs, Rp~{cand['rp_rearth']:.1f}Re\n"
        f"SIMBAD: {cand.get('simbad','N/A')} | Gaia RUWE={cand.get('gaia_ruwe', np.nan):.2f}, BrightNb(<42\")={cand.get('gaia_bright_nb', -1)} ({cand.get('gaia_worst_nb','N/A')}) | CROWDSAP={cand['crowdsap']:.3f}",
        fontsize=9.5,
        fontweight="bold",
    )

    # Panel 1: Full PDCSAP light curve
    ax = axes[0, 0]
    ax.scatter(t_c, pdc_c, s=1.0, c="black", alpha=0.45)
    if ttype == "MULTI-TRANSIT" and np.isfinite(p_d) and p_d > 0:
        for k in range(int(np.floor((t_c.min() - t0) / p_d)), int(np.ceil((t_c.max() - t0) / p_d)) + 1):
            tk = t0 + k * p_d
            if t_c.min() <= tk <= t_c.max():
                ax.axvline(tk, color="crimson", lw=0.8, ls="--", alpha=0.75)
    else:
        ax.axvline(t0, color="crimson", lw=1.2, ls="--", alpha=0.85)
    ax.set_title(
        f"Full PDCSAP LC | Depth={cand['depth_ppm']:.0f}ppm, SNR={cand['local_snr']:.1f}, "
        f"Edge={cand['edge_dist_hr']:.1f}h, Gap={cand['min_gap_dist_hr']:.1f}h",
        fontsize=8.8,
    )
    ax.set_xlabel("Time (BTJD)", fontsize=8.5)
    ax.set_ylabel("Normalized PDCSAP Flux", fontsize=8.5)

    # Compute x-axis in hours from mid-transit
    if ttype == "MULTI-TRANSIT" and np.isfinite(p_d) and p_d > 0:
        x_hr = (((t_c - t0 + 0.5 * p_d) % p_d) - 0.5 * p_d) * 24.0
        xlabel = "Hours from Mid-Transit (Phase-Folded)"
    else:
        x_hr = (t_c - t0) * 24.0
        xlabel = "Hours from Mid-Transit (Single Event)"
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

    # Panel 2: PDCSAP vs SAP zoom/fold
    ax = axes[0, 1]
    ax.scatter(x_hr[zm], pdc_c[zm], s=4, c="steelblue", alpha=0.35, label="PDCSAP 2-min")
    bx, by = _bin(x_hr[zm], pdc_c[zm])
    ax.plot(bx, by, c="crimson", lw=2.0, label="PDCSAP 15-min")
    bx_s, by_s = _bin(x_hr[zm], sap_c[zm])
    ax.plot(bx_s, by_s, c="darkorange", lw=1.6, ls="--", label="SAP 15-min")
    ax.axhline(1.0, color="gray", lw=0.8, ls=":")
    ax.axvspan(-0.5 * dur_hr, 0.5 * dur_hr, color="crimson", alpha=0.08)
    ax.set_title(
        f"PDCSAP vs SAP | SAP={cand['sap_depth_ppm']:.0f}ppm ({cand['sap_depth_sig']:.1f}sig, ratio={cand['sap_pdc_ratio']:.2f}), "
        f"V={cand['v_ratio']:.2f}, OOT_step={cand['oot_step_ppm']:+.0f}ppm",
        fontsize=8.3,
    )
    ax.set_xlabel(xlabel, fontsize=8.5)
    ax.set_ylabel("Normalized Flux", fontsize=8.5)
    ax.legend(fontsize=7.5, loc="lower right")

    # Panel 3: SAP_BKG check (asteroid / scattered light killer)
    ax = axes[1, 0]
    ax.scatter(x_hr[zm], bkg_c[zm], s=4, c="darkgreen", alpha=0.45, label="SAP_BKG (e-/s)")
    bx_b, by_b = _bin(x_hr[zm], bkg_c[zm])
    ax.plot(bx_b, by_b, c="black", lw=1.5, label="15-min median")
    ax.axvspan(-0.5 * dur_hr, 0.5 * dur_hr, color="crimson", alpha=0.10, label="In-transit")
    ax.set_title(
        f"SAP_BKG Check | bkg_shift={cand['bkg_shift']:+.1f} e-/s ({cand['bkg_sig']:+.2f}sig), peak={cand['bkg_peak_sig']:+.2f}sig",
        fontsize=8.8,
    )
    ax.set_xlabel(xlabel, fontsize=8.5)
    ax.set_ylabel("SAP_BKG (e-/s)", fontsize=8.5)
    ax.legend(fontsize=7.5, loc="upper right")

    # Panel 4: Pixel Centroids (MOM_CENTR1 & MOM_CENTR2)
    ax = axes[1, 1]
    ax.scatter(x_hr[zm], c1_c[zm], s=4, c="teal", alpha=0.45, label="dX (MOM_CENTR1)")
    ax.scatter(x_hr[zm], c2_c[zm], s=4, c="purple", alpha=0.45, label="dY (MOM_CENTR2)")
    ax.axvspan(-0.5 * dur_hr, 0.5 * dur_hr, color="crimson", alpha=0.10, label="In-transit")
    ax.axhline(0.0, color="gray", lw=0.8, ls=":")
    ax.set_title(
        f"Centroid Check | dR={cand['mom_dr_px']:.4f} px ({cand['mom_dr_sig']:.2f}sig)",
        fontsize=8.8,
    )
    ax.set_xlabel(xlabel, fontsize=8.5)
    ax.set_ylabel("Centroid Residual (pixels)", fontsize=8.5)
    ax.legend(fontsize=7.5, loc="upper right")

    plt.tight_layout(rect=[0, 0, 1, 0.92])
    plt.savefig(out_path, dpi=150)
    plt.close(fig)


def main():
    t0 = time.time()
    sess = make_session(pool_size=36)
    known_tics = fetch_known_exofop_tics(sess)
    targets, idx91, idx92 = select_fresh_targets(sess, known_tics, n_per_sector=1500)

    print(f"[3/5] Scanning {len(targets)} FRESH light curves with 28 threads (hardened Round-2 filters)...", flush=True)
    hits = []
    done = 0
    with ThreadPoolExecutor(max_workers=28) as ex:
        futs = [ex.submit(scan_one_target, sess, arg) for arg in targets]
        for fut in as_completed(futs):
            done += 1
            res = fut.result()
            if res is not None:
                hits.append(res)
                p_str = f"P~{res['period_est_d']:.4f}d" if np.isfinite(res["period_est_d"]) else "SINGLE"
                print(
                    f"    [GOLD-HIT] TIC {res['tic']} (S{res['sector']}, {res['transit_type']} {p_str}, "
                    f"Tmag={res['tmag']:.1f}, Teff={res['teff']:.0f}K, R={res['radius_rsun']:.2f}Rs, Rp={res['rp_rearth']:.1f}Re): "
                    f"PDC={res['depth_ppm']:.0f}ppm, SAP={res['sap_depth_ppm']:.0f}ppm({res['sap_depth_sig']:.1f}s), "
                    f"BKG={res['bkg_sig']:+.1f}s, dR={res['mom_dr_sig']:.1f}s, SNR={res['local_snr']:.1f}, V={res['v_ratio']:.2f}",
                    flush=True,
                )
            if done % 300 == 0:
                print(
                    f"    ...scanned {done}/{len(targets)} ({time.time()-t0:.1f}s), {len(hits)} hardened hits so far",
                    flush=True,
                )

    print(
        f"[4/5] Scan finished in {time.time()-t0:.1f}s! {len(hits)} hardened planet candidates survived out of {len(targets)} targets.",
        flush=True,
    )
    if not hits:
        pd.DataFrame().to_csv(os.path.join(OUT_DIR, "round2_candidates.csv"), index=False)
        return

    # Deduplicate by TIC keeping highest SNR
    by_tic = {}
    for h in hits:
        if h["tic"] not in by_tic or h["local_snr"] > by_tic[h["tic"]]["local_snr"]:
            by_tic[h["tic"]] = h
    unique_hits = sorted(by_tic.values(), key=lambda x: x["local_snr"], reverse=True)

    print(f"[5/5] Enriching {len(unique_hits)} unique candidates with SIMBAD + ESA Gaia DR3 + BLS + 4-panel PNGs...", flush=True)
    bad_otypes = {"EB*", "Algol", "betaLyr", "WUMa", "V*", "RR*", "Cep", "PulsV*", "Pl", "Planet", "CV*", "SB*"}
    final_rows = []
    for c in unique_hits:
        simbad_str, otype = query_simbad(sess, c["ra"], c["dec"])
        ruwe, gaia_g, n_bright, nb_str = query_gaia_dr3_esa(sess, c["ra"], c["dec"])
        c["simbad"] = simbad_str
        c["simbad_otype"] = otype
        c["gaia_ruwe"] = ruwe
        c["gaia_gmag"] = gaia_g
        c["gaia_bright_nb"] = n_bright
        c["gaia_worst_nb"] = nb_str
        c["in_both_s91_s92"] = (c["tic"] in idx91) and (c["tic"] in idx92)

        # BLS refinement for MULTI-TRANSIT
        t, pdc, sap, bkg, c1, c2, bad = c["_lc"]
        if c["transit_type"] == "MULTI-TRANSIT":
            t_c, f_c = t[~bad], pdc[~bad]
            dur_d = c["duration_hr"] / 24.0
            span = float(t_c[-1] - t_c[0])
            p_min = max(0.45, 4.0 * dur_d)
            p_max = min(25.0, span * 0.9)
            if p_max > p_min:
                bls = BoxLeastSquares(t_c, f_c)
                durs = np.unique(np.clip([dur_d * 0.7, dur_d, dur_d * 1.3], 0.03, p_min * 0.25))
                res_bls = bls.power(np.linspace(p_min, p_max, 8000), durs)
                bi = int(np.argmax(res_bls.power))
                c["bls_period_d"] = float(res_bls.period[bi])
                c["bls_epoch_btjd"] = float(res_bls.transit_time[bi])
                c["bls_duration_hr"] = float(res_bls.duration[bi]) * 24.0
            else:
                c["bls_period_d"] = c["period_est_d"]
                c["bls_epoch_btjd"] = c["btjd"]
                c["bls_duration_hr"] = c["duration_hr"]
        else:
            c["bls_period_d"] = np.nan
            c["bls_epoch_btjd"] = c["btjd"]
            c["bls_duration_hr"] = c["duration_hr"]

        is_known_var = any(bo.lower() == otype.lower() for bo in bad_otypes) or ("EB" in otype)
        c["simbad_clean"] = not is_known_var

        plot_path = os.path.join(PLOT_DIR, f"tic_{c['tic']}_r2_diag.png")
        make_4panel_plot(c, plot_path)
        c["plot_path"] = plot_path

        row = {k: v for k, v in c.items() if k != "_lc"}
        final_rows.append(row)
        print(
            f"    Saved TIC {c['tic']} | SIMBAD={simbad_str} | RUWE={ruwe:.2f} | BrightNb={n_bright} | Plot={plot_path}",
            flush=True,
        )

    df = pd.DataFrame(final_rows)
    out_csv = os.path.join(OUT_DIR, "round2_candidates.csv")
    df.to_csv(out_csv, index=False)
    print(f"Done! Saved {len(df)} Round-2 candidates to {out_csv}", flush=True)


if __name__ == "__main__":
    main()
