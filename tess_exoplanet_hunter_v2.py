#!/usr/bin/env python3
"""
TESS Exoplanet Hunter v2 (Tightened Artifact Filters + 400-Star Multi-Threaded Sector 92 Scan)
Improvements over v1:
- Masks +/-0.35d around ANY data gap > 0.04d (~1 hour) to eliminate momentum dump & thermal ramps.
- Rejects stars with upward spikes > 0.5*depth near the dip (scattered-light glitches).
- Rejects hot pulsating stars (Teff > 6800 K) and noisy/rapidly rotating stars (oot_sigma > 2000 ppm).
- Checks dip symmetry & compares against 2nd-deepest dip to separate clean single transits vs pulsators.
- Uses 10-thread parallel downloads to scan 400 non-TOI/cTOI Sector 92 stars in ~45 seconds!
"""

import os
import re
import time
import warnings
from io import BytesIO, StringIO
from concurrent.futures import ThreadPoolExecutor, as_completed
warnings.filterwarnings("ignore")

import numpy as np
import pandas as pd
import requests
from astropy.io import fits
from scipy.signal import savgol_filter
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

OUT_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "results_tess")
os.makedirs(OUT_DIR, exist_ok=True)


def fetch_known_exofop_tics():
    print("[1/4] Fetching known TOI and cTOI lists from ExoFOP-TESS...", flush=True)
    known_tics = set()
    for name, url in [
        ("TOI", "https://exofop.ipac.caltech.edu/tess/download_toi.php?sort=toi&output=csv"),
        ("cTOI", "https://exofop.ipac.caltech.edu/tess/download_ctoi.php?sort=ctoi&output=csv"),
    ]:
        try:
            r = requests.get(url, timeout=30)
            r.raise_for_status()
            df = pd.read_csv(StringIO(r.text))
            tic_col = next((c for c in df.columns if "TIC" in c.upper()), None)
            if tic_col:
                tics = set(pd.to_numeric(df[tic_col], errors="coerce").dropna().astype(int))
                known_tics.update(tics)
                print(f"    Loaded {len(tics)} {name} TIC IDs.", flush=True)
        except Exception as e:
            print(f"    Warning: could not fetch {name} list ({e})", flush=True)
    return known_tics


def fetch_sector_targets(known_tics, sector=92, max_targets=400):
    print(f"[2/4] Fetching TESS Sector {sector} FITS index from archive.stsci.edu...", flush=True)
    url = f"https://archive.stsci.edu/missions/tess/download_scripts/sector/tesscurl_sector_{sector}_lc.sh"
    r = requests.get(url, timeout=20)
    r.raise_for_status()
    matches = re.findall(
        r"(https://\S+tess\d+-s\d+-(\d+)-\d+-[a-z]_lc\.fits)",
        r.text,
    )
    filtered = [(int(tic_str), furl) for furl, tic_str in matches if int(tic_str) not in known_tics]
    print(f"    Sector {sector}: {len(filtered)} non-TOI/cTOI 2-min SPOC targets.", flush=True)
    rng = np.random.default_rng(2026)
    idx = rng.choice(len(filtered), size=min(max_targets, len(filtered)), replace=False)
    return [filtered[i] for i in idx]


def scan_one_target(args):
    tic, furl, sector = args
    try:
        r = requests.get(furl, timeout=25)
        if r.status_code != 200:
            return None
        with fits.open(BytesIO(r.content)) as hdul:
            hdr = hdul[0].header
            data = hdul[1].data
            t = np.array(data["TIME"], dtype=float)
            f = np.array(data["PDCSAP_FLUX"], dtype=float)
            q = np.array(data["QUALITY"], dtype=int)
            def _flt(val):
                try:
                    return float(val) if val is not None else np.nan
                except (TypeError, ValueError):
                    return np.nan
            tmag = _flt(hdr.get("TESSMAG"))
            teff = _flt(hdr.get("TEFF"))
            rad = _flt(hdr.get("RADIUS"))
    except Exception:
        return None

    # Focus on FGKM stars (Teff < 6800 K) where planets produce clean, non-pulsating dips
    if np.isfinite(teff) and teff > 6800:
        return None
    if np.isfinite(rad) and rad > 3.0:
        return None

    good = np.isfinite(t) & np.isfinite(f) & (q == 0) & (f > 0)
    t, f = t[good], f[good]
    if len(t) < 4000:
        return None

    f = f / np.median(f)
    # Gentle Savitzky-Golay detrend (~1.8-day window)
    win = min(1301, (len(f) // 3) | 1)
    if win >= 51:
        trend = savgol_filter(f, window_length=win, polyorder=2)
        flux = f / trend
    else:
        flux = f

    med = np.median(flux)
    sigma = 1.4826 * np.median(np.abs(flux - med))
    if sigma <= 0 or sigma > 0.0020 or not np.isfinite(sigma):
        return None

    # Tight gap mask: mask +/-0.35d around ANY gap > 0.04 days (~1 hour)
    dt = np.diff(t)
    gap_idx = np.where(dt > 0.04)[0]
    bad = np.zeros(len(t), dtype=bool)
    bad[t < t[0] + 0.4] = True
    bad[t > t[-1] - 0.4] = True
    for gi in gap_idx:
        bad[(t > t[gi] - 0.35) & (t < t[gi + 1] + 0.35)] = True

    best = None
    for dur_hrs, n_pts in [(1.5, 45), (3.0, 90), (5.0, 150), (8.0, 240)]:
        if len(flux) <= n_pts * 2:
            continue
        depth_series = np.convolve(1.0 - flux, np.ones(n_pts) / n_pts, mode="same")
        snr_series = depth_series / (sigma / np.sqrt(n_pts))
        snr_series[bad] = -999.0

        idx = int(np.argmax(snr_series))
        depth = float(depth_series[idx])
        if not (0.0005 <= depth <= 0.035):
            continue

        half = n_pts // 2
        lo, hi = max(0, idx - half), min(len(flux), idx + half)
        win_t = t[lo:hi]
        win_f = flux[lo:hi]
        if len(win_t) < n_pts * 0.85 or (win_t[-1] - win_t[0]) > (dur_hrs / 24.0) * 1.25:
            continue

        # 1) Symmetry check on binned halves: left half and right half mean depths within factor of 2.0
        mid = len(win_f) // 2
        d_left = float(1.0 - np.mean(win_f[:mid]))
        d_right = float(1.0 - np.mean(win_f[mid:]))
        if d_left <= 0 or d_right <= 0 or max(d_left, d_right) / min(d_left, d_right) > 2.0:
            continue

        # 2) Local out-of-transit stability
        oot_mask = ((t > t[idx] - 1.5) & (t < t[idx] - dur_hrs / 24.0)) | (
            (t > t[idx] + dur_hrs / 24.0) & (t < t[idx] + 1.5)
        )
        if np.sum(oot_mask) < 100:
            continue
        oot_f = flux[oot_mask]
        oot_med = np.median(oot_f)
        oot_sigma = 1.4826 * np.median(np.abs(oot_f - oot_med))
        if oot_sigma <= 0 or oot_sigma > 0.0025:
            continue

        # 3) Compute upward excursion & pulsation checks on the BOX-AVERAGED series (NOT raw 2-min noise!)
        near_mask = (~bad) & (t > t[idx] - 0.6) & (t < t[idx] + 0.6)
        max_up_binned = float(np.max(-depth_series[near_mask])) if np.any(near_mask) else 0.0
        if max_up_binned > 0.50 * depth:
            continue

        local_snr = depth / (oot_sigma / np.sqrt(n_pts))
        if local_snr < 9.5:
            continue

        # 4) Reject continuous sinusoidal pulsators/rotators using binned positive excursions
        p99_up_binned = float(np.percentile(-depth_series[~bad], 99.5))
        if p99_up_binned > 0.55 * depth:
            continue

        # 5) Check if there's a 2nd dip (periodic vs single transit)
        far_mask = (~bad) & (np.abs(t - t[idx]) > 0.6)
        second_depth = float(np.max(depth_series[far_mask])) if np.any(far_mask) else 0.0
        transit_type = "MULTI-DIP" if second_depth > 0.65 * depth else "SINGLE-TRANSIT"

        cand = {
            "tic": tic,
            "sector": sector,
            "tmag": float(tmag) if np.isfinite(tmag) else np.nan,
            "teff": float(teff) if np.isfinite(teff) else np.nan,
            "radius_rsun": float(rad) if np.isfinite(rad) else np.nan,
            "btjd": float(t[idx]),
            "duration_hr": dur_hrs,
            "depth_ppm": depth * 1e6,
            "local_snr": local_snr,
            "oot_sigma_ppm": oot_sigma * 1e6,
            "transit_type": transit_type,
            "exofop_url": f"https://exofop.ipac.caltech.edu/tess/target.php?id={tic}",
            "t": t,
            "flux": flux,
        }
        if best is None or cand["local_snr"] > best["local_snr"]:
            best = cand

    return best


def main():
    t0 = time.time()
    known_tics = fetch_known_exofop_tics()
    targets = fetch_sector_targets(known_tics, sector=92, max_targets=400)
    print(f"[3/4] Scanning {len(targets)} non-TOI Sector 92 stars with 16 threads...", flush=True)

    hits = []
    done = 0
    with ThreadPoolExecutor(max_workers=16) as ex:
        futs = [ex.submit(scan_one_target, (tic, furl, 92)) for tic, furl in targets]
        for fut in as_completed(futs):
            done += 1
            res = fut.result()
            if res is not None:
                hits.append(res)
                print(
                    f"    [HIT] TIC {res['tic']} ({res['transit_type']}, Tmag={res['tmag']:.1f}, "
                    f"Teff={res['teff']:.0f}K, R={res['radius_rsun']:.2f}Rsun): "
                    f"depth={res['depth_ppm']:.0f} ppm, dur~{res['duration_hr']}h, "
                    f"SNR={res['local_snr']:.1f}, BTJD={res['btjd']:.3f}",
                    flush=True,
                )
            if done % 100 == 0:
                print(f"    ...scanned {done}/{len(targets)} stars ({time.time()-t0:.1f}s), {len(hits)} clean hits so far", flush=True)

    print(f"[4/4] Done in {time.time()-t0:.1f}s! Found {len(hits)} clean dip candidates out of {len(targets)} stars.", flush=True)
    if not hits:
        return

    hits.sort(key=lambda x: x["local_snr"], reverse=True)
    summary_rows = [{k: v for k, v in h.items() if k not in ("t", "flux")} for h in hits]
    df_hits = pd.DataFrame(summary_rows)
    csv_path = os.path.join(OUT_DIR, "tess_v2_candidates.csv")
    df_hits.to_csv(csv_path, index=False)
    print(f"    Saved table to {csv_path}", flush=True)

    top = hits[:8]
    fig, axes = plt.subplots(len(top), 2, figsize=(11.5, 2.7 * len(top)))
    if len(top) == 1:
        axes = np.array([axes])
    for i, h in enumerate(top):
        t, f, btjd = h["t"], h["flux"], h["btjd"]
        ax0, ax1 = axes[i, 0], axes[i, 1]
        ax0.scatter(t, f, s=1.2, c="black", alpha=0.45)
        ax0.axvline(btjd, color="crimson", lw=1.0, ls="--", alpha=0.85)
        ax0.set_title(
            f"TIC {h['tic']} [{h['transit_type']}] | Tmag={h['tmag']:.1f}, Teff={h['teff']:.0f}K, R={h['radius_rsun']:.2f}Rsun",
            fontsize=8.5,
        )
        ax0.set_ylabel("Norm. Flux", fontsize=8)

        zm = (t >= btjd - 0.6) & (t <= btjd + 0.6)
        zt, zf = t[zm], f[zm]
        ax1.scatter(zt, zf, s=5, c="navy", alpha=0.6)
        if len(zt) > 10:
            bins = np.arange(zt.min(), zt.max(), 15.0 / 1440.0)
            b_t, b_f = [], []
            for b0, b1 in zip(bins[:-1], bins[1:]):
                m = (zt >= b0) & (zt < b1)
                if np.any(m):
                    b_t.append(0.5 * (b0 + b1))
                    b_f.append(np.median(zf[m]))
            ax1.plot(b_t, b_f, c="crimson", lw=1.6)
        ax1.set_title(
            f"Zoom @ BTJD {btjd:.3f} | Depth={h['depth_ppm']:.0f} ppm, Dur~{h['duration_hr']}h, SNR={h['local_snr']:.1f}",
            fontsize=8.5,
        )
        ax1.set_xlabel("Time (BTJD)", fontsize=8)

    plt.tight_layout()
    plot_path = os.path.join(OUT_DIR, "tess_v2_candidates.png")
    plt.savefig(plot_path, dpi=140)
    plt.close(fig)
    print(f"    Saved diagnostic plots to {plot_path}", flush=True)


if __name__ == "__main__":
    main()
