#!/usr/bin/env python3
"""
TESS Sectors 91 & 92 Exoplanet Transit Scanner (Swarm: tess-planets)
Scans 2,200+ non-TOI/cTOI 2-min SPOC targets across Sectors 91 & 92 for
genuine, uncatalogued exoplanet transit candidates (both isolated single-transit
long-period dips and clean U-shaped multi-transit dips).

Filters:
- Excludes all ExoFOP TOI & cTOI TICs.
- Quiet FGKM hosts: Teff < 6800 K, R < 2.5 Rsun, OOT scatter <= 2000 ppm.
- Strict >=1h gap masking (+/-0.35d around any gap > 0.04d, plus 0.4d edges).
- Depth 0.05% - 3.0% (500 - 30,000 ppm).
- Box-averaged upward-spike & sinusoidal pulsator rejection.
- Symmetry & U-shape (flat-bottom vs V-shape) metrics.
- Multi-transit odd/even depth comparison & phase-0.5 secondary eclipse check.
- Pixel centroid shift check (MOM_CENTR1 / MOM_CENTR2) directly from SPOC FITS.
"""

import os
import re
import time
import json
import warnings
from io import BytesIO, StringIO
from concurrent.futures import ThreadPoolExecutor, as_completed

warnings.filterwarnings("ignore")

import numpy as np
import pandas as pd
import requests
from requests.adapters import HTTPAdapter
from astropy.io import fits
from scipy.signal import savgol_filter

OUT_DIR = "/Users/a2251/.gemini/antigravity/scratch/astro-hunter/swarm_tess_planets"
os.makedirs(OUT_DIR, exist_ok=True)


def make_session(pool_size=32):
    sess = requests.Session()
    adapter = HTTPAdapter(pool_connections=pool_size, pool_maxsize=pool_size, max_retries=2)
    sess.mount("https://", adapter)
    sess.mount("http://", adapter)
    return sess


def fetch_known_exofop_tics(sess):
    print("[1/4] Fetching known TOI and cTOI lists from ExoFOP-TESS...", flush=True)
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
    # Also exclude TIC 419729543 (already found in prior run)
    known_tics.add(419729543)
    print(f"    Total excluded TICs: {len(known_tics)}", flush=True)
    return known_tics


def fetch_sector_index(sess, sector):
    url = f"https://archive.stsci.edu/missions/tess/download_scripts/sector/tesscurl_sector_{sector}_lc.sh"
    r = sess.get(url, timeout=30)
    r.raise_for_status()
    matches = re.findall(
        r"(https://\S+tess\d+-s\d+-(\d+)-\d+-[a-z]_lc\.fits)",
        r.text,
    )
    return {int(tic_str): furl for furl, tic_str in matches}


def select_targets(sess, known_tics, n_per_sector=1100):
    print("[2/4] Fetching TESS Sectors 91 & 92 FITS indices from archive.stsci.edu...", flush=True)
    idx91 = fetch_sector_index(sess, 91)
    idx92 = fetch_sector_index(sess, 92)
    print(f"    Sector 91 total: {len(idx91)} | Sector 92 total: {len(idx92)}", flush=True)

    # Save indices for Stage 2 multi-sector lookup
    with open(os.path.join(OUT_DIR, "sector_91_92_index.json"), "w") as f:
        json.dump({"91": {str(k): v for k, v in idx91.items()}, "92": {str(k): v for k, v in idx92.items()}}, f)

    filt91 = [(tic, furl, 91) for tic, furl in idx91.items() if tic not in known_tics]
    filt92 = [(tic, furl, 92) for tic, furl in idx92.items() if tic not in known_tics]
    overlap = set(idx91.keys()) & set(idx92.keys()) - known_tics
    print(
        f"    Non-TOI/cTOI: S91={len(filt91)}, S92={len(filt92)}, Overlap(S91&S92)={len(overlap)}",
        flush=True,
    )

    rng = np.random.default_rng(91922026)
    sel91_idx = rng.choice(len(filt91), size=min(n_per_sector, len(filt91)), replace=False)
    sel92_idx = rng.choice(len(filt92), size=min(n_per_sector, len(filt92)), replace=False)

    targets = [filt91[i] for i in sel91_idx] + [filt92[i] for i in sel92_idx]
    # Deduplicate by (tic, sector)
    print(f"    Selected {len(targets)} target-sector light curves to scan.", flush=True)
    return targets


def _flt(val):
    try:
        return float(val) if val is not None else np.nan
    except (TypeError, ValueError):
        return np.nan


def find_dip_peaks(t, depth_series, bad, min_depth, min_sep_days=0.45):
    """Greedy peak finder for separated transit dips."""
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


def compute_centroid_shift(t, c1, c2, dip_times, dur_days):
    """Compute in-transit vs local out-of-transit centroid shift in pixels and sigma."""
    in_tr = np.zeros(len(t), dtype=bool)
    oot = np.zeros(len(t), dtype=bool)
    hw = 0.5 * dur_days
    for bt in dip_times:
        in_tr |= np.abs(t - bt) <= hw
        oot |= (np.abs(t - bt) > 1.5 * dur_days) & (np.abs(t - bt) <= 4.0 * dur_days)
    oot &= ~in_tr
    valid = np.isfinite(c1) & np.isfinite(c2)
    in_tr &= valid
    oot &= valid
    if np.sum(in_tr) < 10 or np.sum(oot) < 30:
        return np.nan, np.nan, np.nan
    dc1 = np.median(c1[in_tr]) - np.median(c1[oot])
    dc2 = np.median(c2[in_tr]) - np.median(c2[oot])
    s1 = 1.4826 * np.median(np.abs(c1[oot] - np.median(c1[oot]))) / np.sqrt(np.sum(in_tr))
    s2 = 1.4826 * np.median(np.abs(c2[oot] - np.median(c2[oot]))) / np.sqrt(np.sum(in_tr))
    shift_px = float(np.hypot(dc1, dc2))
    err_px = float(np.hypot(s1, s2)) if (s1 > 0 and s2 > 0) else np.nan
    shift_sig = shift_px / err_px if (np.isfinite(err_px) and err_px > 0) else np.nan
    return shift_px, shift_sig, float(dc1)


def scan_one_target(sess, args):
    tic, furl, sector = args
    try:
        r = sess.get(furl, timeout=25)
        if r.status_code != 200:
            return None
        with fits.open(BytesIO(r.content)) as hdul:
            hdr = hdul[0].header
            data = hdul[1].data
            t = np.array(data["TIME"], dtype=float)
            f = np.array(data["PDCSAP_FLUX"], dtype=float)
            q = np.array(data["QUALITY"], dtype=int)
            c1 = np.array(data["MOM_CENTR1"], dtype=float) if "MOM_CENTR1" in data.columns.names else np.full_like(t, np.nan)
            c2 = np.array(data["MOM_CENTR2"], dtype=float) if "MOM_CENTR2" in data.columns.names else np.full_like(t, np.nan)
            tmag = _flt(hdr.get("TESSMAG"))
            teff = _flt(hdr.get("TEFF"))
            rad = _flt(hdr.get("RADIUS"))
            ra = _flt(hdr.get("RA_OBJ"))
            dec = _flt(hdr.get("DEC_OBJ"))
    except Exception:
        return None

    # Quiet FGKM host cuts: Teff < 6800 K, R < 2.5 Rsun
    if np.isfinite(teff) and teff >= 6800:
        return None
    if np.isfinite(rad) and rad >= 2.5:
        return None

    good = np.isfinite(t) & np.isfinite(f) & (q == 0) & (f > 0)
    t, f, c1, c2 = t[good], f[good], c1[good], c2[good]
    if len(t) < 4000:
        return None

    f = f / np.median(f)
    # 2-pass gentle Savitzky-Golay detrend (~1.8-day window) with dip masking
    win = min(1301, (len(f) // 3) | 1)
    if win >= 51:
        trend1 = savgol_filter(f, window_length=win, polyorder=2)
        res1 = f / trend1
        s1 = 1.4826 * np.median(np.abs(res1 - np.median(res1)))
        if s1 > 0:
            dip_mask = res1 < (1.0 - 3.5 * s1)
            if np.any(dip_mask) and np.sum(~dip_mask) > win:
                f_interp = np.interp(t, t[~dip_mask], f[~dip_mask])
                trend = savgol_filter(f_interp, window_length=win, polyorder=2)
            else:
                trend = trend1
        else:
            trend = trend1
        flux = f / trend
    else:
        flux = f

    med = np.median(flux)
    sigma = 1.4826 * np.median(np.abs(flux - med))
    if sigma <= 0 or sigma > 0.0020 or not np.isfinite(sigma):
        return None

    # Strict >=1h gap mask: mask +/-0.35d around ANY gap > 0.04 days (~1 hour)
    dt = np.diff(t)
    gap_idx = np.where(dt > 0.04)[0]
    bad = np.zeros(len(t), dtype=bool)
    bad[t < t[0] + 0.40] = True
    bad[t > t[-1] - 0.40] = True
    for gi in gap_idx:
        bad[(t > t[gi] - 0.35) & (t < t[gi + 1] + 0.35)] = True

    best = None
    for dur_hrs, n_pts in [(1.5, 45), (2.5, 75), (4.0, 120), (6.0, 180), (8.0, 240)]:
        if len(flux) <= n_pts * 2:
            continue
        depth_series = np.convolve(1.0 - flux, np.ones(n_pts) / n_pts, mode="same")
        snr_series = depth_series / (sigma / np.sqrt(n_pts))
        snr_series[bad] = -999.0

        idx = int(np.argmax(snr_series))
        depth = float(depth_series[idx])
        # Planet depth range: 0.05% - 3.0% (500 - 30,000 ppm)
        if not (0.0005 <= depth <= 0.030):
            continue

        half = n_pts // 2
        lo, hi = max(0, idx - half), min(len(flux), idx + half)
        win_t = t[lo:hi]
        win_f = flux[lo:hi]
        dur_days = dur_hrs / 24.0
        if len(win_t) < n_pts * 0.85 or (win_t[-1] - win_t[0]) > dur_days * 1.25:
            continue

        # 1) Symmetry check on binned halves
        mid = len(win_f) // 2
        d_left = float(1.0 - np.mean(win_f[:mid]))
        d_right = float(1.0 - np.mean(win_f[mid:]))
        if d_left <= 0 or d_right <= 0 or max(d_left, d_right) / min(d_left, d_right) > 1.85:
            continue

        # 2) Local out-of-transit stability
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

        # 3) Box-averaged upward-spike rejection near dip
        near_mask = (~bad) & (t > t[idx] - 0.65) & (t < t[idx] + 0.65)
        max_up_binned = float(np.max(-depth_series[near_mask])) if np.any(near_mask) else 0.0
        if max_up_binned > 0.45 * depth:
            continue

        local_snr = depth / (oot_sigma / np.sqrt(n_pts))
        if local_snr < 10.0:
            continue

        # 4) Global sinusoidal pulsator/rotator rejection on box-averaged positive excursions
        p995_up_binned = float(np.percentile(-depth_series[~bad], 99.5))
        if p995_up_binned > 0.50 * depth:
            continue

        # 5) U-shape vs V-shape ratio: central 30% depth / full box depth
        # Flat-bottom U-shape ~ 1.0-1.35; sharp triangular V-shape ~ 1.6-2.0
        c_lo = max(0, idx - max(3, int(0.15 * n_pts)))
        c_hi = min(len(flux), idx + max(3, int(0.15 * n_pts)))
        d_center = float(1.0 - np.mean(flux[c_lo:c_hi]))
        v_ratio = d_center / depth if depth > 0 else 9.9

        # 6) Find all dips to classify MULTI-TRANSIT vs SINGLE-TRANSIT
        peaks = find_dip_peaks(t, depth_series, bad, min_depth=0.55 * depth, min_sep_days=max(0.45, 2.5 * dur_days))
        n_dips = len(peaks)
        period_est = np.nan
        odd_even_diff_frac = np.nan
        sec_depth_ratio = np.nan
        dip_times = [p[1] for p in peaks]

        if n_dips >= 2:
            transit_type = "MULTI-TRANSIT"
            diffs = np.diff(dip_times)
            # Median smallest spacing as initial period estimate
            period_est = float(np.median(diffs))
            # Check odd/even depth mismatch if >= 3 dips (or 2 dips)
            dip_depths = [p[2] for p in peaks]
            odd_d = np.mean(dip_depths[0::2])
            even_d = np.mean(dip_depths[1::2])
            odd_even_diff_frac = abs(odd_d - even_d) / max(odd_d, even_d)
            if odd_even_diff_frac > 0.30:
                continue

            # Check phase-0.5 secondary eclipse (if period_est is well-behaved)
            if period_est > 4.0 * dur_days:
                sec_times = [bt + 0.5 * period_est for bt in dip_times]
                sec_vals = []
                for st in sec_times:
                    m = (~bad) & (np.abs(t - st) < 0.25 * dur_days)
                    if np.any(m):
                        sec_vals.append(float(np.max(depth_series[m])))
                if sec_vals:
                    sec_depth_ratio = float(np.mean(sec_vals)) / depth
                    # Reject obvious eclipsing binaries with clear secondary eclipses
                    if sec_depth_ratio > 0.35 and (np.mean(sec_vals) / (oot_sigma / np.sqrt(n_pts))) > 4.0:
                        continue
        else:
            transit_type = "SINGLE-TRANSIT"
            # For single transits, require slightly higher SNR and stricter U/cleanliness
            if local_snr < 11.5:
                continue

        # 7) Pixel centroid shift check
        shift_px, shift_sig, _ = compute_centroid_shift(t, c1, c2, dip_times, dur_days)
        # Reject blatant centroid shifts (> 5 sigma AND > 0.05 px)
        if np.isfinite(shift_sig) and shift_sig > 5.0 and shift_px > 0.05:
            continue

        # Implied planet radius (Earth radii) if stellar radius is known
        rp_rearth = float(rad * np.sqrt(depth) * 109.076) if np.isfinite(rad) else np.nan

        cand = {
            "tic": tic,
            "sector": sector,
            "ra": ra,
            "dec": dec,
            "tmag": tmag,
            "teff": teff,
            "radius_rsun": rad,
            "transit_type": transit_type,
            "n_dips": n_dips,
            "btjd": float(t[idx]),
            "period_est_d": period_est,
            "duration_hr": dur_hrs,
            "depth_ppm": depth * 1e6,
            "rp_rearth_est": rp_rearth,
            "local_snr": local_snr,
            "oot_sigma_ppm": oot_sigma * 1e6,
            "v_ratio": v_ratio,
            "odd_even_diff_frac": odd_even_diff_frac,
            "sec_depth_ratio": sec_depth_ratio,
            "centroid_shift_px": shift_px,
            "centroid_shift_sig": shift_sig,
            "furl": furl,
            "exofop_url": f"https://exofop.ipac.caltech.edu/tess/target.php?id={tic}",
        }
        if best is None or cand["local_snr"] > best["local_snr"]:
            best = cand

    return best


def main():
    t0 = time.time()
    sess = make_session(pool_size=32)
    known_tics = fetch_known_exofop_tics(sess)
    targets = select_targets(sess, known_tics, n_per_sector=1100)

    print(f"[3/4] Scanning {len(targets)} target-sector light curves with 24 threads...", flush=True)
    hits = []
    done = 0
    with ThreadPoolExecutor(max_workers=24) as ex:
        futs = [ex.submit(scan_one_target, sess, arg) for arg in targets]
        for fut in as_completed(futs):
            done += 1
            res = fut.result()
            if res is not None:
                hits.append(res)
                p_str = f"P~{res['period_est_d']:.3f}d" if np.isfinite(res["period_est_d"]) else "SINGLE"
                rp_str = f"{res['rp_rearth_est']:.1f}Re" if np.isfinite(res["rp_rearth_est"]) else "?Re"
                print(
                    f"    [HIT] TIC {res['tic']} (S{res['sector']}, {res['transit_type']} {p_str}, "
                    f"Tmag={res['tmag']:.1f}, Teff={res['teff']:.0f}K, R={res['radius_rsun']:.2f}Rs, Rp~{rp_str}): "
                    f"depth={res['depth_ppm']:.0f}ppm, dur={res['duration_hr']}h, SNR={res['local_snr']:.1f}, "
                    f"V={res['v_ratio']:.2f}, cshift={res['centroid_shift_sig']:.1f}sig",
                    flush=True,
                )
            if done % 250 == 0:
                print(
                    f"    ...scanned {done}/{len(targets)} ({time.time()-t0:.1f}s), {len(hits)} hits so far",
                    flush=True,
                )

    print(
        f"[4/4] Scan complete in {time.time()-t0:.1f}s! Found {len(hits)} raw planet candidates out of {len(targets)} light curves.",
        flush=True,
    )
    if not hits:
        return

    df = pd.DataFrame(hits)
    df = df.sort_values(by="local_snr", ascending=False).reset_index(drop=True)
    out_csv = os.path.join(OUT_DIR, "stage1_planet_hits.csv")
    df.to_csv(out_csv, index=False)
    print(f"    Saved {len(df)} Stage-1 hits to {out_csv}", flush=True)


if __name__ == "__main__":
    main()
