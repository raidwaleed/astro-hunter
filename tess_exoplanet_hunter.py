#!/usr/bin/env python3
"""
TESS Exoplanet Hunter (Single-Transit & Missed-Dip Search via Direct NASA MAST Sector FITS)
Uses NASA MAST's static sector download index (zero Mashup API latency!), excludes all
known ExoFOP-TESS TOIs & cTOIs, downloads recent 2-minute SPOC light curve FITS files
directly, and scans for isolated single-transit dips missed by automated pipelines.
"""

import os
import re
import time
import warnings
from io import BytesIO, StringIO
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
    """Download official ExoFOP-TESS TOI and cTOI tables to filter out known candidates."""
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


def fetch_recent_sector_lc_urls(known_tics, max_targets=35):
    """Fetch direct SPOC light curve FITS URLs from MAST's static sector index."""
    print("[2/4] Fetching latest TESS sector FITS index from archive.stsci.edu...", flush=True)
    for sector in [92, 91, 90, 89, 88, 87, 86, 85, 84, 83, 82, 80]:
        url = f"https://archive.stsci.edu/missions/tess/download_scripts/sector/tesscurl_sector_{sector}_lc.sh"
        try:
            r = requests.get(url, timeout=15)
            if r.status_code == 200 and "fits" in r.text:
                # Extract (tic_id, fits_url) pairs from curl commands
                matches = re.findall(
                    r"(https://mast\.stsci\.edu/api/v0\.1/Download/file\?uri=mast:TESS/product/tess\d+-s\d+-(\d+)-\d+-[a-z]_lc\.fits)",
                    r.text,
                )
                if not matches:
                    matches = re.findall(
                        r"(https://\S+tess\d+-s\d+-(\d+)-\d+-[a-z]_lc\.fits)",
                        r.text,
                    )
                filtered = [(int(tic_str), furl) for furl, tic_str in matches if int(tic_str) not in known_tics]
                print(
                    f"    Sector {sector}: {len(matches)} total 2-min SPOC targets, "
                    f"{len(filtered)} non-TOI/cTOI.",
                    flush=True,
                )
                rng = np.random.default_rng(42)
                idx = rng.choice(len(filtered), size=min(max_targets, len(filtered)), replace=False)
                return sector, [filtered[i] for i in idx]
        except Exception:
            continue
    return None, []


def scan_fits_lightcurve(fits_bytes):
    """Parse TESS SPOC FITS light curve and scan for isolated high-SNR single-transit dips."""
    with fits.open(BytesIO(fits_bytes)) as hdul:
        hdr = hdul[0].header
        data = hdul[1].data
        t = np.array(data["TIME"], dtype=float)
        f = np.array(data["PDCSAP_FLUX"], dtype=float)
        q = np.array(data["QUALITY"], dtype=int)
        tmag = hdr.get("TESSMAG", np.nan)
        teff = hdr.get("TEFF", np.nan)

    good = np.isfinite(t) & np.isfinite(f) & (q == 0) & (f > 0)
    t, f = t[good], f[good]
    if len(t) < 2000:
        return None

    # Normalize
    med0 = np.median(f)
    f = f / med0

    # Gentle detrending with Savitzky-Golay (~1.5 day window = 1081 pts at 2-min cadence)
    win = min(1081, (len(f) // 3) | 1)
    if win >= 51:
        trend = savgol_filter(f, window_length=win, polyorder=2)
        flux = f / trend
    else:
        flux = f

    med = np.median(flux)
    sigma = 1.4826 * np.median(np.abs(flux - med))
    if sigma <= 0 or not np.isfinite(sigma):
        return None

    # Mask edges and +/-0.35d around data gaps (downlink / momentum dumps)
    dt = np.diff(t)
    gap_idx = np.where(dt > 0.4)[0]
    bad = np.zeros(len(t), dtype=bool)
    bad[t < t[0] + 0.35] = True
    bad[t > t[-1] - 0.35] = True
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
        half = n_pts // 2
        lo, hi = max(0, idx - half), min(len(flux), idx + half)
        win_t = t[lo:hi]
        win_f = flux[lo:hi]
        if len(win_t) < n_pts * 0.75 or (win_t[-1] - win_t[0]) > (dur_hrs / 24.0) * 1.4:
            continue

        frac_below = float(np.mean((1.0 - win_f) > 1.5 * sigma))
        oot_mask = ((t > t[idx] - 1.5) & (t < t[idx] - dur_hrs / 24.0)) | (
            (t > t[idx] + dur_hrs / 24.0) & (t < t[idx] + 1.5)
        )
        if np.sum(oot_mask) < 60:
            continue
        oot_med = np.median(flux[oot_mask])
        oot_sigma = 1.4826 * np.median(np.abs(flux[oot_mask] - oot_med))
        local_snr = depth / (oot_sigma / np.sqrt(n_pts)) if oot_sigma > 0 else 0.0

        # Planetary-scale depth (0.04% to 4%), coherent dip, high local SNR
        if 0.0004 <= depth <= 0.04 and frac_below >= 0.65 and local_snr >= 8.0:
            cand = {
                "btjd": float(t[idx]),
                "duration_hr": dur_hrs,
                "depth_ppm": depth * 1e6,
                "local_snr": local_snr,
                "oot_sigma_ppm": oot_sigma * 1e6,
                "tmag": float(tmag) if np.isfinite(tmag) else np.nan,
                "teff": float(teff) if np.isfinite(teff) else np.nan,
                "t": t,
                "flux": flux,
            }
            if best is None or cand["local_snr"] > best["local_snr"]:
                best = cand

    return best


def main():
    known_tics = fetch_known_exofop_tics()
    sector, targets = fetch_recent_sector_lc_urls(known_tics, max_targets=35)
    if not targets:
        print("Could not fetch sector FITS index.")
        return

    print(f"[3/4] Downloading & scanning {len(targets)} non-TOI light curves from Sector {sector}...", flush=True)
    hits = []
    sess = requests.Session()
    for i, (tic, furl) in enumerate(targets, 1):
        try:
            r = sess.get(furl, timeout=25)
            if r.status_code != 200:
                continue
            cand = scan_fits_lightcurve(r.content)
            if cand is not None:
                print(
                    f"    [HIT {i}/{len(targets)}] TIC {tic} (Tmag={cand['tmag']:.1f}, Teff={cand['teff']:.0f}K): "
                    f"depth={cand['depth_ppm']:.0f} ppm, dur~{cand['duration_hr']}h, "
                    f"SNR={cand['local_snr']:.1f}, BTJD={cand['btjd']:.3f}",
                    flush=True,
                )
                hits.append({
                    "tic": tic,
                    "sector": sector,
                    "tmag": cand["tmag"],
                    "teff": cand["teff"],
                    "btjd": cand["btjd"],
                    "duration_hr": cand["duration_hr"],
                    "depth_ppm": cand["depth_ppm"],
                    "local_snr": cand["local_snr"],
                    "oot_sigma_ppm": cand["oot_sigma_ppm"],
                    "exofop_url": f"https://exofop.ipac.caltech.edu/tess/target.php?id={tic}",
                    "t": cand["t"],
                    "flux": cand["flux"],
                })
        except Exception as e:
            print(f"    [{i}/{len(targets)}] TIC {tic} skipped: {e}", flush=True)

    print(f"[4/4] Scan complete: {len(hits)} high-SNR uncatalogued dip candidates out of {len(targets)} stars.", flush=True)
    if not hits:
        return

    hits.sort(key=lambda x: x["local_snr"], reverse=True)
    summary_rows = [{k: v for k, v in h.items() if k not in ("t", "flux")} for h in hits]
    df_hits = pd.DataFrame(summary_rows)
    csv_path = os.path.join(OUT_DIR, "tess_dip_candidates.csv")
    df_hits.to_csv(csv_path, index=False)
    print(f"    Saved candidate table to {csv_path}", flush=True)

    # Plot top 6 hits
    top = hits[:6]
    fig, axes = plt.subplots(len(top), 2, figsize=(11, 2.8 * len(top)))
    if len(top) == 1:
        axes = np.array([axes])

    for i, h in enumerate(top):
        t, f, btjd = h["t"], h["flux"], h["btjd"]
        ax0, ax1 = axes[i, 0], axes[i, 1]
        ax0.scatter(t, f, s=1.2, c="black", alpha=0.45)
        ax0.axvline(btjd, color="crimson", lw=1.0, ls="--", alpha=0.85)
        ax0.set_title(
            f"TIC {h['tic']} (Sector {h['sector']}, Tmag={h['tmag']:.1f}, Teff={h['teff']:.0f}K) — Full LC",
            fontsize=8.5,
        )
        ax0.set_ylabel("Norm. Flux", fontsize=8)

        zm = (t >= btjd - 0.8) & (t <= btjd + 0.8)
        zt, zf = t[zm], f[zm]
        ax1.scatter(zt, zf, s=5, c="navy", alpha=0.65)
        # 15-min binned curve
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
    plot_path = os.path.join(OUT_DIR, "tess_dip_candidates.png")
    plt.savefig(plot_path, dpi=140)
    plt.close(fig)
    print(f"    Saved diagnostic plots to {plot_path}", flush=True)


if __name__ == "__main__":
    main()
