#!/usr/bin/env python3
"""
TESS Exoplanet Transit Scanner — Round 4 (Sectors 96 & 93 + CROWDSAP >= 0.80 + Inline TPF Diff-Image)
1. Targets TESS Sectors 96 & 93 (fallback 95, 94 if fewer available) via archive.stsci.edu
   and scans 3,500 FRESH non-TOI/cTOI 2-min SPOC targets (excluding ExoFOP TOI/cTOI & all prior TICs).
2. Embeds ALL hardened filters:
   - CROWDSAP >= 0.80 (paired with automatic TPF Out-minus-In diff-image offset < 8" => ON-TARGET vs NEB)
   - SAP_BKG asteroid/scattered-light filter: |bkg_sig| < 6.0 & peak < 6.0
   - SAP_FLUX confirmation: sap_depth_sig >= 5.0 & sap_depth / pdc_depth >= 0.40
   - edge_dist >= 18 hr, min_gap_dist >= 12 hr, |oot_step| < 0.35 * depth, raw trend < 1.5%
   - Centroid shift: mom_dr_sig < 4.0
   - Quiet FGKM dwarf hosts: finite Teff < 6800 K, finite R* < 2.0 Rsun
   - Depth 0.05%-3.0%, Rp < 22 Re, U-shape (V <= 1.55), odd/even & secondary eclipse rejection
   - Enhanced multi-transit sensitivity: box widths 0.8h–8.0h, local_snr >= 8.5 for multi-transit (>=10.5 single)
3. For EVERY surviving candidate:
   - Downloads TPF from tesscurl_sector_{S}_tp.sh
   - Computes Out-minus-In transit difference image + WCS offset (<8" => ON-TARGET vs NEB)
   - Queries ESA Gaia DR3 TAP (with VizieR I/355/gaiadr3 fallback), Harvard SIMBAD TAP, and ExoFOP-TESS
   - Saves 4-panel LC PNG + 2-panel TPF Difference-Image PNG + round4_candidates.csv in round4/.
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
from astropy.wcs import WCS
from astropy.timeseries import BoxLeastSquares
from scipy.signal import savgol_filter
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

BASE_DIR = "/Users/a2251/.gemini/antigravity/scratch/astro-hunter/swarm_tess_planets"
OUT_DIR = os.path.join(BASE_DIR, "round4")
PLOT_DIR = os.path.join(OUT_DIR, "plots")
os.makedirs(PLOT_DIR, exist_ok=True)

SIMBAD_TAP = "https://simbad.harvard.edu/simbad/sim-tap/sync"
GAIA_ESA_TAP = "https://gea.esac.esa.int/tap-server/tap/sync"
VIZIER_TAP = "https://tapvizier.cds.unistra.fr/TAPVizieR/tap/sync"
CANDIDATE_SECTORS = [96, 93, 95, 94]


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

    # Exclude prior hits from R1/R2/R3
    for csv_p in [
        os.path.join(BASE_DIR, "stage1_planet_hits.csv"),
        os.path.join(BASE_DIR, "round2", "round2_candidates.csv"),
        os.path.join(BASE_DIR, "round3", "round3_candidates.csv"),
    ]:
        if os.path.exists(csv_p):
            try:
                df_prev = pd.read_csv(csv_p)
                if "tic" in df_prev.columns:
                    known_tics.update(df_prev["tic"].dropna().astype(int).tolist())
            except Exception:
                pass
    known_tics.add(419729543)
    print(f"    Total excluded TICs (TOI/cTOI + prior hits): {len(known_tics)}", flush=True)
    return known_tics


def select_round4_targets(sess, known_tics, total_targets=3500):
    print(f"[2/5] Discovering populated TESS sectors in priority order {CANDIDATE_SECTORS}...", flush=True)
    populated = []
    for sec in CANDIDATE_SECTORS:
        url = f"https://archive.stsci.edu/missions/tess/download_scripts/sector/tesscurl_sector_{sec}_lc.sh"
        try:
            r = sess.get(url, timeout=25)
            if r.status_code != 200:
                print(f"    Sector {sec}: HTTP {r.status_code} (not available)", flush=True)
                continue
            matches = re.findall(r"(https://\S+tess\d+-s\d+-(\d+)-\d+-[a-z]_lc\.fits)", r.text)
            if len(matches) < 500:
                print(f"    Sector {sec}: only {len(matches)} LCs (skipping)", flush=True)
                continue
            sec_dict = {int(tic_str): furl for furl, tic_str in matches}
            fresh = [(tic, furl, sec) for tic, furl in sec_dict.items() if tic not in known_tics]
            # If falling back to S95 or S94, skip exact Round-3 RNG sample (seed 20260303, 1750 per sector)
            if sec in (95, 94):
                rng_r3 = np.random.default_rng(20260303)
                r3_idx = set(rng_r3.choice(len(fresh), size=min(1750, len(fresh)), replace=False).tolist())
                fresh = [x for idx_i, x in enumerate(fresh) if idx_i not in r3_idx]
            print(f"    Sector {sec}: POPULATED! {len(sec_dict)} total LCs, {len(fresh)} fresh non-TOI/cTOI.", flush=True)
            populated.append((sec, fresh))
            if len(populated) >= 2:
                break
        except Exception as e:
            print(f"    Sector {sec}: error ({e})", flush=True)

    if not populated:
        raise RuntimeError("Could not find any populated TESS sectors!")

    rng = np.random.default_rng(20260404)
    targets = []
    chosen_tics = set()
    per_sec = total_targets // len(populated)
    for i, (sec, fresh) in enumerate(populated):
        need = total_targets - len(targets) if i == len(populated) - 1 else per_sec
        avail = [x for x in fresh if x[0] not in chosen_tics]
        idx = rng.choice(len(avail), size=min(need, len(avail)), replace=False)
        for j in idx:
            targets.append(avail[j])
            chosen_tics.add(avail[j][0])

    sec_list = [s for s, _ in populated]
    with open(os.path.join(OUT_DIR, "scanned_tics_r4.json"), "w") as f:
        json.dump({"sectors": sec_list, "tics": sorted(chosen_tics)}, f)
    print(f"    Selected {len(targets)} FRESH targets across sectors {sec_list}.", flush=True)
    return targets, sec_list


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


def find_dip_peaks(t, depth_series, bad, min_depth, min_sep_days=0.40):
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
    hw = 0.5 * dur_days
    in_tr = np.zeros(len(t), dtype=bool)
    oot = np.zeros(len(t), dtype=bool)
    for bt in dip_times:
        in_tr |= np.abs(t - bt) <= hw
        oot |= (np.abs(t - bt) > 1.2 * dur_days) & (np.abs(t - bt) <= max(0.8, 3.5 * dur_days))
    oot &= ~in_tr

    edge_dist_hr = min(min(bt - t[0], t[-1] - bt) for bt in dip_times) * 24.0
    if len(gap_times) > 0:
        min_gap_dist_hr = min(float(np.min(np.abs(gap_times - bt))) for bt in dip_times) * 24.0
    else:
        min_gap_dist_hr = 999.0

    bt0 = dip_times[0]
    m_pre = (t >= bt0 - max(0.7, 3.0 * dur_days)) & (t < bt0 - 1.2 * dur_days)
    m_post = (t > bt0 + 1.2 * dur_days) & (t <= bt0 + max(0.7, 3.0 * dur_days))
    oot_step = float(np.median(pdc_flux[m_post]) - np.median(pdc_flux[m_pre])) if (np.sum(m_pre) >= 15 and np.sum(m_post) >= 15) else np.nan

    valid_sap = np.isfinite(sap_flux)
    in_s, oot_s = in_tr & valid_sap, oot & valid_sap
    if np.sum(in_s) >= 10 and np.sum(oot_s) >= 30:
        sap_med_oot = float(np.median(sap_flux[oot_s]))
        sap_sig_oot = 1.4826 * float(np.median(np.abs(sap_flux[oot_s] - sap_med_oot)))
        sap_depth = float(sap_med_oot - np.mean(sap_flux[in_s]))
        sap_depth_sig = sap_depth / (sap_sig_oot / np.sqrt(np.sum(in_s))) if sap_sig_oot > 0 else 0.0
    else:
        sap_depth, sap_depth_sig = np.nan, np.nan

    valid_bkg = np.isfinite(bkg)
    in_b, oot_b = in_tr & valid_bkg, oot & valid_bkg
    if np.sum(in_b) >= 10 and np.sum(oot_b) >= 30:
        bkg_med_oot = float(np.median(bkg[oot_b]))
        bkg_sig_oot = 1.4826 * float(np.median(np.abs(bkg[oot_b] - bkg_med_oot)))
        bkg_shift = float(np.median(bkg[in_b]) - bkg_med_oot)
        bkg_sig = bkg_shift / (bkg_sig_oot / np.sqrt(np.sum(in_b))) if bkg_sig_oot > 0 else 0.0
        bkg_peak_sig = float(np.percentile(bkg[in_b], 95) - bkg_med_oot) / bkg_sig_oot if bkg_sig_oot > 0 else 0.0
    else:
        bkg_shift, bkg_sig, bkg_peak_sig = np.nan, np.nan, np.nan

    valid_c = np.isfinite(c1) & np.isfinite(c2)
    in_c, oot_c = in_tr & valid_c, oot & valid_c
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

            # Round-4 host & crowding cuts (CROWDSAP >= 0.80 + inline TPF diff-image check)
            if not (np.isfinite(crowdsap) and crowdsap >= 0.80):
                return None
            if not (np.isfinite(teff) and teff < 6800.0):
                return None
            if not (np.isfinite(rad) and rad < 2.0):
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
    for dur_hrs, n_pts in [(0.8, 24), (1.5, 45), (2.5, 75), (4.0, 120), (6.0, 180), (8.0, 240)]:
        if len(flux) <= n_pts * 2:
            continue
        depth_series = np.convolve(1.0 - flux, np.ones(n_pts) / n_pts, mode="same")
        snr_series = depth_series / (sigma / np.sqrt(n_pts))
        snr_series[bad] = -999.0

        idx = int(np.argmax(snr_series))
        depth = float(depth_series[idx])
        if not (0.0005 <= depth <= 0.030):
            continue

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

        mid = len(win_f) // 2
        d_left = float(1.0 - np.mean(win_f[:mid]))
        d_right = float(1.0 - np.mean(win_f[mid:]))
        if d_left <= 0 or d_right <= 0 or max(d_left, d_right) / min(d_left, d_right) > 1.80:
            continue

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

        near_mask = (~bad) & (t > t[idx] - 0.65) & (t < t[idx] + 0.65)
        max_up_binned = float(np.max(-depth_series[near_mask])) if np.any(near_mask) else 0.0
        if max_up_binned > 0.45 * depth:
            continue

        local_snr = depth / (oot_sigma / np.sqrt(n_pts))
        if local_snr < 8.5:
            continue

        p995_up_binned = float(np.percentile(-depth_series[~bad], 99.5))
        if p995_up_binned > 0.50 * depth:
            continue

        c_lo = max(0, idx - max(3, int(0.15 * n_pts)))
        c_hi = min(len(flux), idx + max(3, int(0.15 * n_pts)))
        d_center = float(1.0 - np.mean(flux[c_lo:c_hi]))
        v_ratio = d_center / depth if depth > 0 else 9.9
        if v_ratio > 1.55:
            continue

        peaks = find_dip_peaks(t, depth_series, bad, min_depth=0.55 * depth, min_sep_days=max(0.40, 2.5 * dur_days))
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

        diag = compute_dip_diagnostics(t, flux, sap_flux, bkg, c1, c2, dip_times, dur_days, gap_times)

        # Hardened filters
        if not np.isfinite(diag["bkg_sig"]) or abs(diag["bkg_sig"]) >= 6.0:
            continue
        if np.isfinite(diag["bkg_peak_sig"]) and diag["bkg_peak_sig"] >= 6.0:
            continue
        if not np.isfinite(diag["sap_depth_sig"]) or diag["sap_depth_sig"] < 5.0:
            continue
        sap_pdc_ratio = diag["sap_depth"] / depth if depth > 0 else 0.0
        if sap_pdc_ratio < 0.40:
            continue
        if diag["edge_dist_hr"] < 18.0 or diag["min_gap_dist_hr"] < 12.0:
            continue
        if not np.isfinite(diag["oot_step"]) or abs(diag["oot_step"]) >= 0.35 * depth:
            continue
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


def fetch_tp_index(sess, sector):
    url = f"https://archive.stsci.edu/missions/tess/download_scripts/sector/tesscurl_sector_{sector}_tp.sh"
    try:
        r = sess.get(url, timeout=30)
        r.raise_for_status()
        matches = re.findall(r"(https://\S+tess\d+-s\d+-(\d+)-\d+-[a-z]_tp\.fits)", r.text)
        return {int(tic_str): furl for furl, tic_str in matches}
    except Exception as e:
        print(f"    Warning: could not fetch TP index for sector {sector}: {e}", flush=True)
        return {}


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


def query_gaia_dr3(sess, ra, dec, radius_arcsec=42.0):
    adql_esa = (
        f"SELECT source_id, ra, dec, phot_g_mean_mag, ruwe, "
        f"DISTANCE(POINT('ICRS', ra, dec), POINT('ICRS', {ra:.6f}, {dec:.6f}))*3600.0 AS sep_arcsec "
        f"FROM gaiadr3.gaia_source "
        f"WHERE 1=CONTAINS(POINT('ICRS', ra, dec), CIRCLE('ICRS', {ra:.6f}, {dec:.6f}, {radius_arcsec/3600.0:.6f})) "
        f"ORDER BY sep_arcsec ASC"
    )
    df = None
    try:
        r = sess.post(GAIA_ESA_TAP, data={"REQUEST": "doQuery", "LANG": "ADQL", "FORMAT": "csv", "QUERY": adql_esa}, timeout=20)
        r.raise_for_status()
        df = pd.read_csv(StringIO(r.text))
    except Exception:
        adql_viz = (
            f'SELECT Source AS source_id, RA_ICRS AS ra, DE_ICRS AS dec, Gmag AS phot_g_mean_mag, RUWE AS ruwe, '
            f"DISTANCE(POINT('ICRS', RA_ICRS, DE_ICRS), POINT('ICRS', {ra:.6f}, {dec:.6f}))*3600.0 AS sep_arcsec "
            f'FROM "I/355/gaiadr3" '
            f"WHERE 1=CONTAINS(POINT('ICRS', RA_ICRS, DE_ICRS), CIRCLE('ICRS', {ra:.6f}, {dec:.6f}, {radius_arcsec/3600.0:.6f})) "
            f"ORDER BY sep_arcsec ASC"
        )
        try:
            r = sess.post(VIZIER_TAP, data={"REQUEST": "doQuery", "LANG": "ADQL", "FORMAT": "csv", "QUERY": adql_viz}, timeout=25)
            r.raise_for_status()
            df = pd.read_csv(StringIO(r.text))
        except Exception as e:
            return np.nan, np.nan, -1, f"ERR:{str(e)[:25]}", pd.DataFrame()

    if df is None or df.empty:
        return np.nan, np.nan, 0, "NONE", pd.DataFrame()
    prim = df.iloc[0]
    g_prim = float(prim["phot_g_mean_mag"]) if np.isfinite(prim["phot_g_mean_mag"]) else np.nan
    ruwe = float(prim["ruwe"]) if np.isfinite(prim["ruwe"]) else np.nan
    nb = df.iloc[1:].copy()
    if nb.empty:
        return ruwe, g_prim, 0, "NONE", df
    nb["dG"] = nb["phot_g_mean_mag"] - g_prim
    bright = nb[nb["dG"] < 4.0]
    if len(bright) > 0:
        w = bright.sort_values("dG").iloc[0]
        nb_str = f"sep={w['sep_arcsec']:.1f}\", dG={w['dG']:+.2f}"
    else:
        nb_str = f"faintest sep={nb.iloc[0]['sep_arcsec']:.1f}\", dG={nb.iloc[0]['dG']:+.2f}"
    return ruwe, g_prim, len(bright), nb_str, df


def query_exofop_status(sess, tic):
    url = f"https://exofop.ipac.caltech.edu/tess/target.php?id={tic}"
    try:
        r = sess.get(url, timeout=20)
        if r.status_code != 200:
            return f"HTTP_{r.status_code}"
        txt = r.text
        has_toi = "TOI-" in txt or bool(re.search(r"TOI\s*\(\s*[1-9]", txt))
        has_ctoi = bool(re.search(r"CTOI\s*\(\s*[1-9]", txt))
        has_tce = bool(re.search(r"TCE\s*\(\s*[1-9]", txt))
        return f"TOI={int(has_toi)},cTOI={int(has_ctoi)},TCE={int(has_tce)}"
    except Exception as e:
        return f"ERR:{str(e)[:20]}"


def run_tpf_diff_image(sess, tp_url, cand, gaia_df, out_plot_path):
    if not tp_url:
        return np.nan, "NO_TPF_URL", np.nan, np.nan
    try:
        r = sess.get(tp_url, timeout=35)
        r.raise_for_status()
        with fits.open(BytesIO(r.content)) as hdul:
            data = hdul[1].data
            t = np.array(data["TIME"], dtype=float)
            flux_cube = np.array(data["FLUX"], dtype=float)
            q = np.array(data["QUALITY"], dtype=int)
            aperture = np.array(hdul[2].data, dtype=int)
            wcs = WCS(hdul[2].header)
    except Exception as e:
        return np.nan, f"TPF_ERR:{str(e)[:20]}", np.nan, np.nan

    valid = np.isfinite(t) & (q == 0)
    t = t[valid]
    flux_cube = flux_cube[valid]

    ttype = cand["transit_type"]
    p_d = cand.get("bls_period_d", cand["period_est_d"])
    t0 = cand.get("bls_epoch_btjd", cand["btjd"])
    dur_d = cand.get("bls_duration_hr", cand["duration_hr"]) / 24.0

    if ttype == "MULTI-TRANSIT" and np.isfinite(p_d) and p_d > 0:
        phase = ((t - t0 + 0.5 * p_d) % p_d) - 0.5 * p_d
        in_tr = np.abs(phase) <= 0.45 * dur_d
        oot = (np.abs(phase) > 1.2 * dur_d) & (np.abs(phase) <= max(0.8, 3.5 * dur_d))
    else:
        in_tr = np.abs(t - t0) <= 0.45 * dur_d
        oot = (np.abs(t - t0) > 1.2 * dur_d) & (np.abs(t - t0) <= max(0.8, 3.5 * dur_d))

    if np.sum(in_tr) < 5 or np.sum(oot) < 15:
        return np.nan, "TOO_FEW_FRAMES", np.nan, np.nan

    oot_img = np.nanmedian(flux_cube[oot], axis=0)
    in_img = np.nanmedian(flux_cube[in_tr], axis=0)
    diff_img = oot_img - in_img

    diff_clean = np.where(np.isfinite(diff_img), diff_img, -np.inf)
    peak_r, peak_c = np.unravel_index(int(np.argmax(diff_clean)), diff_clean.shape)

    r0, r1 = max(0, peak_r - 1), min(diff_img.shape[0], peak_r + 2)
    c0, c1 = max(0, peak_c - 1), min(diff_img.shape[1], peak_c + 2)
    sub = np.maximum(np.nan_to_num(diff_img[r0:r1, c0:c1], nan=0.0), 0.0)
    if np.sum(sub) > 0:
        rr, cc = np.mgrid[r0:r1, c0:c1]
        cent_r = float(np.sum(rr * sub) / np.sum(sub))
        cent_c = float(np.sum(cc * sub) / np.sum(sub))
    else:
        cent_r, cent_c = float(peak_r), float(peak_c)

    ra_diff, dec_diff = wcs.all_pix2world([[cent_c, cent_r]], 0)[0]
    ra_tgt, dec_tgt = cand["ra"], cand["dec"]
    cosd = np.cos(np.radians(dec_tgt))
    offset_arcsec = float(np.hypot((ra_diff - ra_tgt) * cosd, dec_diff - dec_tgt) * 3600.0)
    flag = "ON-TARGET" if offset_arcsec < 8.0 else "NEB"

    fig, axes = plt.subplots(1, 2, figsize=(11.5, 5.2))
    fig.suptitle(
        f"TIC {cand['tic']} (S{cand['sector']}) TPF Difference-Image Localization | "
        f"Offset = {offset_arcsec:.2f}\" => {flag}",
        fontsize=10.5,
        fontweight="bold",
        color="darkgreen" if flag == "ON-TARGET" else "crimson",
    )

    tgt_col, tgt_row = wcs.all_world2pix([[ra_tgt, dec_tgt]], 0)[0]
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
                    rect = plt.Rectangle((c_i - 0.5, r_i - 0.5), 1, 1, fill=False, ec="cyan", lw=1.1, alpha=0.8)
                    ax.add_patch(rect)
        if gaia_df is not None and not gaia_df.empty:
            g_sub = gaia_df[gaia_df["phot_g_mean_mag"] < 17.0]
            if not g_sub.empty:
                g_pix = wcs.all_world2pix(np.column_stack([g_sub["ra"], g_sub["dec"]]), 0)
                ax.scatter(g_pix[:, 0], g_pix[:, 1], s=25, facecolors="none", edgecolors="white", lw=1.0, label="Gaia G<17")
        ax.scatter([tgt_col], [tgt_row], marker="*", s=160, c="lime", edgecolors="black", lw=0.8, label="Target TIC")
        ax.scatter([cent_c], [cent_r], marker="x", s=110, c="red", lw=2.0, label=f"Diff Peak ({offset_arcsec:.1f}\")")
        ax.set_title(title, fontsize=9.5)
        ax.set_xlabel("TPF Column (px)")
        ax.set_ylabel("TPF Row (px)")
        ax.legend(fontsize=7.5, loc="upper right")

    plt.tight_layout(rect=[0, 0, 1, 0.93])
    plt.savefig(out_plot_path, dpi=150)
    plt.close(fig)
    return offset_arcsec, flag, float(ra_diff), float(dec_diff)


def make_4panel_lc_plot(cand, out_path):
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
        f"TPF: {cand.get('tpf_flag','N/A')} ({cand.get('tpf_offset_arcsec', np.nan):.1f}\") | CROWDSAP={cand['crowdsap']:.3f} | "
        f"Gaia RUWE={cand.get('gaia_ruwe', np.nan):.2f}, BrightNb={cand.get('gaia_bright_nb', -1)} | SIMBAD: {cand.get('simbad','N/A')}",
        fontsize=9.2,
        fontweight="bold",
    )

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
    targets, sec_list = select_round4_targets(sess, known_tics, total_targets=3500)

    print(f"[3/5] Scanning {len(targets)} FRESH targets (CROWDSAP>=0.80 + all hardened filters) with 28 threads...", flush=True)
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
                    f"Tmag={res['tmag']:.1f}, Teff={res['teff']:.0f}K, R={res['radius_rsun']:.2f}Rs, CROWDSAP={res['crowdsap']:.3f}, Rp={res['rp_rearth']:.1f}Re): "
                    f"PDC={res['depth_ppm']:.0f}ppm, SAP={res['sap_depth_ppm']:.0f}ppm({res['sap_depth_sig']:.1f}s), "
                    f"BKG={res['bkg_sig']:+.1f}s, dR={res['mom_dr_sig']:.1f}s, SNR={res['local_snr']:.1f}, V={res['v_ratio']:.2f}",
                    flush=True,
                )
            if done % 350 == 0:
                print(
                    f"    ...scanned {done}/{len(targets)} ({time.time()-t0:.1f}s), {len(hits)} hardened hits so far",
                    flush=True,
                )

    print(
        f"[4/5] Scan finished in {time.time()-t0:.1f}s! {len(hits)} hardened candidates survived out of {len(targets)} targets in sectors {sec_list}.",
        flush=True,
    )
    if not hits:
        pd.DataFrame().to_csv(os.path.join(OUT_DIR, "round4_candidates.csv"), index=False)
        print("    Saved empty round4_candidates.csv (0 survivors).", flush=True)
        return

    by_tic = {}
    for h in hits:
        if h["tic"] not in by_tic or h["local_snr"] > by_tic[h["tic"]]["local_snr"]:
            by_tic[h["tic"]] = h
    unique_hits = sorted(by_tic.values(), key=lambda x: x["local_snr"], reverse=True)

    hit_sectors = sorted(set(c["sector"] for c in unique_hits))
    tp_indices = {sec: fetch_tp_index(sess, sec) for sec in hit_sectors}

    print(f"[5/5] Running BLS + TPF Difference-Image + Gaia DR3 + SIMBAD + ExoFOP + PNGs for {len(unique_hits)} survivors...", flush=True)
    bad_otypes = {"EB*", "Algol", "betaLyr", "WUMa", "V*", "RR*", "Cep", "PulsV*", "Pl", "Planet", "CV*", "SB*"}
    final_rows = []
    for c in unique_hits:
        t, pdc, sap, bkg, c1, c2, bad = c["_lc"]
        if c["transit_type"] == "MULTI-TRANSIT":
            t_c, f_c = t[~bad], pdc[~bad]
            dur_d = c["duration_hr"] / 24.0
            span = float(t_c[-1] - t_c[0])
            p_min = max(0.40, 4.0 * dur_d)
            p_max = min(25.0, span * 0.9)
            if p_max > p_min:
                bls = BoxLeastSquares(t_c, f_c)
                durs = np.unique(np.clip([dur_d * 0.7, dur_d, dur_d * 1.3], 0.025, p_min * 0.25))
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

        simbad_str, otype = query_simbad(sess, c["ra"], c["dec"])
        ruwe, gaia_g, n_bright, nb_str, gaia_df = query_gaia_dr3(sess, c["ra"], c["dec"])
        exofop_status = query_exofop_status(sess, c["tic"])

        c["simbad"] = simbad_str
        c["simbad_otype"] = otype
        c["simbad_clean"] = not (any(bo.lower() == otype.lower() for bo in bad_otypes) or ("EB" in otype))
        c["gaia_ruwe"] = ruwe
        c["gaia_gmag"] = gaia_g
        c["gaia_bright_nb"] = n_bright
        c["gaia_worst_nb"] = nb_str
        c["exofop_status"] = exofop_status

        tp_url = tp_indices.get(c["sector"], {}).get(c["tic"], "")
        tpf_plot_path = os.path.join(PLOT_DIR, f"tic_{c['tic']}_r4_tpf.png")
        offset_arcsec, tpf_flag, ra_diff, dec_diff = run_tpf_diff_image(sess, tp_url, c, gaia_df, tpf_plot_path)
        c["tpf_url"] = tp_url
        c["tpf_offset_arcsec"] = offset_arcsec
        c["tpf_flag"] = tpf_flag
        c["tpf_diff_ra"] = ra_diff
        c["tpf_diff_dec"] = dec_diff
        c["tpf_plot_path"] = tpf_plot_path if os.path.exists(tpf_plot_path) else ""

        lc_plot_path = os.path.join(PLOT_DIR, f"tic_{c['tic']}_r4_lc.png")
        make_4panel_lc_plot(c, lc_plot_path)
        c["lc_plot_path"] = lc_plot_path

        final_rows.append({k: v for k, v in c.items() if k != "_lc"})
        print(
            f"    TIC {c['tic']} (S{c['sector']}) | TPF={tpf_flag} ({offset_arcsec:.1f}\") | "
            f"SIMBAD={simbad_str} | RUWE={ruwe:.2f} | ExoFOP={exofop_status}",
            flush=True,
        )

    df = pd.DataFrame(final_rows)
    out_csv = os.path.join(OUT_DIR, "round4_candidates.csv")
    df.to_csv(out_csv, index=False)
    print(f"Done! Saved {len(df)} Round-4 candidates to {out_csv}", flush=True)


if __name__ == "__main__":
    main()
