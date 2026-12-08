#!/usr/bin/env python3
"""
TESS Sectors 91 & 92 Variable Star & Eclipsing Binary Scanner
Scans 1,200+ non-TOI/cTOI 2-min SPOC targets (prioritizing targets observed in BOTH S91 & S92)
to discover genuine, uncatalogued eclipsing binaries (EA/EB/EW), heartbeat stars, and striking periodic variables.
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
from astropy.timeseries import LombScargle

OUT_DIR = "/Users/a2251/.gemini/antigravity/scratch/astro-hunter/swarm_variables"
os.makedirs(OUT_DIR, exist_ok=True)

SKIP_TICS = {419729543}


def fetch_known_exofop_tics():
    print("[1/4] Fetching known TOI and cTOI lists from ExoFOP-TESS...", flush=True)
    known_tics = set(SKIP_TICS)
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


def fetch_sector_map(sector):
    url = f"https://archive.stsci.edu/missions/tess/download_scripts/sector/tesscurl_sector_{sector}_lc.sh"
    r = requests.get(url, timeout=30)
    r.raise_for_status()
    matches = re.findall(
        r"(https://\S+tess\d+-s\d+-(\d+)-\d+-[a-z]_lc\.fits)",
        r.text,
    )
    return {int(tic_str): furl for furl, tic_str in matches}


def fetch_target_list(known_tics, target_count=1500):
    print("[2/4] Fetching TESS Sector 91 & 92 FITS indices from archive.stsci.edu...", flush=True)
    s91 = fetch_sector_map(91)
    s92 = fetch_sector_map(92)
    print(f"    Raw counts: S91={len(s91)}, S92={len(s92)}", flush=True)

    s91_clean = {tic: url for tic, url in s91.items() if tic not in known_tics}
    s92_clean = {tic: url for tic, url in s92.items() if tic not in known_tics}

    both_tics = sorted(set(s91_clean.keys()) & set(s92_clean.keys()))
    only_s91 = sorted(set(s91_clean.keys()) - set(s92_clean.keys()))
    only_s92 = sorted(set(s92_clean.keys()) - set(s91_clean.keys()))
    print(
        f"    Non-TOI/cTOI: BOTH S91&S92={len(both_tics)}, S91-only={len(only_s91)}, S92-only={len(only_s92)}",
        flush=True,
    )

    rng = np.random.default_rng(2026091)
    targets = []

    # Prioritize multi-sector (S91 & S92) targets!
    n_both = min(len(both_tics), target_count)
    if n_both > 0:
        idx = rng.choice(len(both_tics), size=n_both, replace=False)
        for i in idx:
            tic = both_tics[i]
            targets.append((tic, s92_clean[tic], s91_clean[tic], True))

    rem = target_count - len(targets)
    if rem > 0:
        pool = [(tic, s92_clean[tic], None, False) for tic in only_s92] + [
            (tic, s91_clean[tic], None, False) for tic in only_s91
        ]
        if pool:
            idx = rng.choice(len(pool), size=min(rem, len(pool)), replace=False)
            for i in idx:
                targets.append(pool[i])

    print(
        f"    Selected {len(targets)} targets ({sum(1 for x in targets if x[3])} multi-sector S91+S92).",
        flush=True,
    )
    return targets


def _flt(val):
    try:
        return float(val) if val is not None else np.nan
    except (TypeError, ValueError):
        return np.nan


def scan_one_target(item):
    tic, primary_url, secondary_url, is_multi = item
    try:
        r = requests.get(primary_url, timeout=25)
        if r.status_code != 200:
            return None
        with fits.open(BytesIO(r.content)) as hdul:
            hdr = hdul[0].header
            data = hdul[1].data
            t = np.array(data["TIME"], dtype=float)
            f = np.array(data["PDCSAP_FLUX"], dtype=float)
            q = np.array(data["QUALITY"], dtype=int)
            ra = _flt(hdr.get("RA_OBJ"))
            dec = _flt(hdr.get("DEC_OBJ"))
            tmag = _flt(hdr.get("TESSMAG"))
            teff = _flt(hdr.get("TEFF"))
            rad = _flt(hdr.get("RADIUS"))
            sector = int(hdr.get("SECTOR", 0))
    except Exception:
        return None

    good = np.isfinite(t) & np.isfinite(f) & (q == 0) & (f > 0)
    t, f = t[good], f[good]
    if len(t) < 4000:
        return None

    # Normalize by upper-half median (75th percentile) so deep eclipses don't pull baseline down
    base = np.percentile(f, 75)
    if base <= 0 or not np.isfinite(base):
        return None
    f = f / base

    # Mask +/-0.25d around gaps > 0.04d and +/-0.25d at sector edges
    dt = np.diff(t)
    gap_idx = np.where(dt > 0.04)[0]
    bad = np.zeros(len(t), dtype=bool)
    bad[t < t[0] + 0.25] = True
    bad[t > t[-1] - 0.25] = True
    for gi in gap_idx:
        bad[(t > t[gi] - 0.25) & (t < t[gi + 1] + 0.25)] = True

    tc, fc = t[~bad], f[~bad]
    if len(tc) < 3000:
        return None

    # Basic robust statistics
    p01, p05, p50, p95, p99 = np.percentile(fc, [0.5, 5, 50, 95, 99.5])
    amp_tot = p99 - p01
    if amp_tot < 0.008:  # Require >= 0.8% amplitude for striking variable / EB
        return None

    # Estimate point-to-point scatter (high-frequency noise)
    ptp_sigma = 1.4826 * np.median(np.abs(np.diff(fc))) / np.sqrt(2.0)
    if ptp_sigma <= 0 or not np.isfinite(ptp_sigma):
        return None

    # Signal-to-noise of total variability relative to point-to-point scatter
    var_snr = amp_tot / ptp_sigma
    if var_snr < 8.0:
        return None

    # Bin to ~10 minutes (0.007 d) for fast Lomb-Scargle and dip analysis
    t_min, t_max = tc[0], tc[-1]
    bins = np.arange(t_min, t_max, 0.007)
    idx_b = np.digitize(tc, bins)
    # Fast binning using pandas or bincount
    counts = np.bincount(idx_b)
    valid_b = counts >= 2
    if np.sum(valid_b) < 300:
        return None
    sum_t = np.bincount(idx_b, weights=tc)
    sum_f = np.bincount(idx_b, weights=fc)
    bt = sum_t[valid_b] / counts[valid_b]
    bf = sum_f[valid_b] / counts[valid_b]

    bp01, bp10, bp50, bp90, bp99 = np.percentile(bf, [0.5, 10, 50, 90, 99.5])
    b_iqr = bp90 - bp10
    dip_depth = bp50 - bp01
    up_amp = bp99 - bp50
    b_ptp = 1.4826 * np.median(np.abs(np.diff(bf))) / np.sqrt(2.0)
    if b_ptp <= 0:
        b_ptp = ptp_sigma / np.sqrt(5.0)

    # Downward asymmetry (strong indicator of detached EA eclipsing binaries)
    down_asym = dip_depth / max(up_amp, 1e-4)

    # Count distinct deep eclipses/dips separated by >= 0.3 days
    dip_thresh = bp50 - max(0.008, 6.0 * b_ptp, 0.35 * dip_depth)
    in_dip = bf < dip_thresh
    dip_times = []
    if np.any(in_dip):
        # Find contiguous dip segments
        d_idx = np.where(in_dip)[0]
        splits = np.where(np.diff(bt[d_idx]) > 0.20)[0] + 1
        groups = np.split(d_idx, splits)
        for g in groups:
            if len(g) >= 2:  # at least ~20 min duration
                min_i = g[np.argmin(bf[g])]
                dip_times.append((float(bt[min_i]), float(bp50 - bf[min_i])))

    n_dips = len(dip_times)

    # Lomb-Scargle periodogram (0.08 d to 14 d)
    ls = LombScargle(bt, bf)
    freq, power = ls.autopower(minimum_frequency=1.0 / 14.0, maximum_frequency=1.0 / 0.08, samples_per_peak=5)
    best_i = int(np.argmax(power))
    ls_power = float(power[best_i])
    ls_period = float(1.0 / freq[best_i])

    # Classify candidate type
    cand_class = None
    score = 0.0

    # 1. Detached EA Eclipsing Binary: >= 2 deep dips, strongly downward-asymmetric
    if n_dips >= 2 and dip_depth >= 0.012 and down_asym >= 2.2 and (dip_depth / b_ptp) >= 12.0:
        cand_class = "EA_CAND"
        score = min(dip_depth * 100.0, 40.0) + min(down_asym * 3.0, 20.0) + min(n_dips * 2.0, 15.0)
        if is_multi:
            score += 10.0

    # 2. Heartbeat star: flat baseline (small IQR) + both sharp up & down pulses, or sharp pulse
    elif (
        b_iqr > 0
        and dip_depth >= 0.005
        and up_amp >= 0.005
        and (dip_depth + up_amp) / b_iqr >= 6.0
        and (dip_depth / b_ptp) >= 8.0
        and (up_amp / b_ptp) >= 8.0
    ):
        cand_class = "HB_CAND"
        score = ((dip_depth + up_amp) / b_iqr) * 3.0 + (10.0 if is_multi else 0.0)

    # 3. High-power periodic variable (EW / EB / RR / HADS / Cepheid)
    elif ls_power >= 0.55 and (bp99 - bp01) >= 0.025 and (bp99 - bp01) / b_ptp >= 15.0:
        if down_asym >= 1.4:
            cand_class = "EB_EW_CAND"
        else:
            cand_class = "PER_VAR_CAND"
        score = ls_power * 40.0 + min((bp99 - bp01) * 100.0, 30.0) + (10.0 if is_multi else 0.0)

    if cand_class is None:
        return None

    return {
        "tic": tic,
        "sector_screened": sector,
        "is_multi_s91_s92": is_multi,
        "ra": ra,
        "dec": dec,
        "tmag": tmag,
        "teff": teff,
        "radius_rsun": rad,
        "cand_class": cand_class,
        "score": round(score, 2),
        "amp_pct": round((bp99 - bp01) * 100.0, 3),
        "dip_depth_pct": round(dip_depth * 100.0, 3),
        "up_amp_pct": round(up_amp * 100.0, 3),
        "down_asym": round(down_asym, 2),
        "n_dips": n_dips,
        "ls_period_d": round(ls_period, 5),
        "ls_power": round(ls_power, 4),
        "snr_dip": round(dip_depth / b_ptp, 1),
        "url_primary": primary_url,
        "url_secondary": secondary_url or "",
    }


def main():
    t0 = time.time()
    known_tics = fetch_known_exofop_tics()
    targets = fetch_target_list(known_tics, target_count=1500)

    print(f"[3/4] Scanning {len(targets)} targets with 20 threads...", flush=True)
    hits = []
    done = 0
    with ThreadPoolExecutor(max_workers=20) as ex:
        futs = [ex.submit(scan_one_target, item) for item in targets]
        for fut in as_completed(futs):
            done += 1
            res = fut.result()
            if res is not None:
                hits.append(res)
            if done % 250 == 0 or done == len(targets):
                print(
                    f"    ...scanned {done}/{len(targets)} stars ({time.time()-t0:.1f}s), {len(hits)} variable hits",
                    flush=True,
                )

    print(f"[4/4] Done in {time.time()-t0:.1f}s! Found {len(hits)} variable candidates.", flush=True)
    if not hits:
        return

    df = pd.DataFrame(hits).sort_values("score", ascending=False).reset_index(drop=True)
    csv_path = os.path.join(OUT_DIR, "raw_s91_s92_variable_hits.csv")
    df.to_csv(csv_path, index=False)
    print(f"Saved {len(df)} raw hits to {csv_path}", flush=True)
    print("\nClass breakdown:", flush=True)
    print(df["cand_class"].value_counts().to_string(), flush=True)
    print("\nTop 25 raw hits:", flush=True)
    cols = [
        "tic", "is_multi_s91_s92", "tmag", "cand_class", "score",
        "dip_depth_pct", "down_asym", "n_dips", "ls_period_d", "ls_power",
    ]
    print(df[cols].head(25).to_string(index=False), flush=True)


if __name__ == "__main__":
    main()
