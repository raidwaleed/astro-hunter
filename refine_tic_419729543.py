#!/usr/bin/env python3
"""
Multi-Sector TESS Ephemeris Refinement for TIC 419729543 (for AAVSO VSX submission)
Searches all TESS sectors for TIC 419729543, downloads available SPOC light curves,
measures all primary & secondary eclipse times, and computes a high-precision
VSX-ready ephemeris (BJD_TDB / HJD, Period, Type EA, Primary/Secondary depths & durations).
"""

import os
import warnings
warnings.filterwarnings("ignore")

import numpy as np
import pandas as pd
import lightkurve as lk
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

OUT_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "results_tess")
os.makedirs(OUT_DIR, exist_ok=True)


def main():
    print("[1/3] Searching NASA MAST for all TESS sectors of TIC 419729543...", flush=True)
    sr = lk.search_lightcurve("TIC 419729543", mission="TESS")
    print(f"    Found {len(sr)} total light curve products across all pipelines:", flush=True)
    print(sr, flush=True)

    # Prefer SPOC 120s, fallback to QLP/TESS-SPOC if needed
    spoc = sr[sr.author == "SPOC"]
    use_sr = spoc if len(spoc) > 0 else sr
    print(f"\n[2/3] Downloading {len(use_sr)} light curves ({use_sr.author[0] if len(use_sr)>0 else 'none'})...", flush=True)
    lcs = use_sr.download_all()
    if lcs is None or len(lcs) == 0:
        print("No light curves downloaded.")
        return

    all_t, all_f = [], []
    for lc in lcs:
        lc_clean = lc.remove_nans().normalize()
        t = lc_clean.time.value
        f = lc_clean.flux.value
        all_t.append(t)
        all_f.append(f)
        print(f"    Sector {lc.meta.get('SECTOR')}: {len(t)} pts, BTJD {t.min():.2f} - {t.max():.2f}", flush=True)

    t = np.concatenate(all_t)
    f = np.concatenate(all_f)
    order = np.argsort(t)
    t, f = t[order], f[order]

    # Initial ephemeris from Sector 92: T0_pri = 3807.36478 BTJD, P = 13.18644 d (2 * 6.59322)
    t0_init = 3807.36478
    p_init = 13.18644

    # Refine period with a fine grid around p_init (especially if multiple sectors exist!)
    print("\n[3/3] Refining period & measuring all primary/secondary eclipses...", flush=True)
    span = t.max() - t.min()
    if span > 40:
        # Fine period search +/- 0.15 days around p_init
        p_grid = np.linspace(p_init - 0.15, p_init + 0.15, 6000)
        best_p, best_score = p_init, -1e9
        for p_try in p_grid:
            ph = ((t - t0_init + 0.5 * p_try) % p_try) / p_try - 0.5
            in_pri = np.abs(ph * p_try) < 0.08
            if np.sum(in_pri) > 20:
                score = float(np.mean(1.0 - f[in_pri]))
                if score > best_score:
                    best_score = score
                    best_p = float(p_try)
        p_ref = best_p
    else:
        p_ref = p_init

    # Measure individual primary and secondary eclipse centers across the full dataset
    n_min = int(np.floor((t.min() - t0_init) / p_ref)) - 1
    n_max = int(np.ceil((t.max() - t0_init) / p_ref)) + 1

    pri_epochs, pri_times, pri_depths = [], [], []
    sec_times, sec_depths = [], []

    for n in range(n_min, n_max + 1):
        # Primary at phase 0
        t_pred = t0_init + n * p_ref
        m = (t > t_pred - 0.30) & (t < t_pred + 0.30)
        if np.sum(m) >= 15:
            oot = ((t > t_pred - 0.65) & (t < t_pred - 0.22)) | ((t > t_pred + 0.22) & (t < t_pred + 0.65))
            base = np.median(f[oot]) if np.sum(oot) > 10 else 1.0
            sub_t, sub_f = t[m], f[m] / base
            dip = np.clip(1.0 - sub_f, 0, None)
            if np.max(dip) > 0.004:
                tc = float(np.sum(sub_t * dip**2) / np.sum(dip**2))
                core = np.abs(sub_t - tc) < 0.04
                dc = float(1.0 - np.median(sub_f[core])) if np.any(core) else float(np.max(dip))
                pri_epochs.append(n)
                pri_times.append(tc)
                pri_depths.append(dc)
                print(f"    Primary   E={n:4d}: BTJD {tc:.5f} (BJD {tc+2457000:.5f}), depth={dc*100:.3f}%", flush=True)

        # Secondary at phase 0.5
        t_sec = t0_init + (n + 0.5) * p_ref
        ms = (t > t_sec - 0.30) & (t < t_sec + 0.30)
        if np.sum(ms) >= 15:
            oot = ((t > t_sec - 0.65) & (t < t_sec - 0.22)) | ((t > t_sec + 0.22) & (t < t_sec + 0.65))
            base = np.median(f[oot]) if np.sum(oot) > 10 else 1.0
            sub_t, sub_f = t[ms], f[ms] / base
            dip = np.clip(1.0 - sub_f, 0, None)
            if np.max(dip) > 0.0025:
                tc = float(np.sum(sub_t * dip**2) / np.sum(dip**2))
                core = np.abs(sub_t - tc) < 0.04
                dc = float(1.0 - np.median(sub_f[core])) if np.any(core) else float(np.max(dip))
                sec_times.append(tc)
                sec_depths.append(dc)
                print(f"    Secondary E={n+0.5:4.1f}: BTJD {tc:.5f} (BJD {tc+2457000:.5f}), depth={dc*100:.3f}%", flush=True)

    if len(pri_times) >= 2:
        p_final, t0_final = np.polyfit(pri_epochs, pri_times, 1)
    else:
        p_final, t0_final = p_ref, t0_init

    # Estimate primary & secondary eclipse durations (full width where flux < 1 - 0.001)
    ph = ((t - t0_final) % p_final) / p_final  # [0, 1]
    ph_c = ((t - t0_final + 0.5 * p_final) % p_final) / p_final - 0.5
    m_p = np.abs(ph_c * p_final) < 0.35
    in_p = m_p & (f < 1.0 - 0.0012)
    dur_pri_hr = (np.percentile(ph_c[in_p] * p_final, 95) - np.percentile(ph_c[in_p] * p_final, 5)) * 24.0 if np.sum(in_p) > 5 else np.nan

    print("\n================ VSX-READY EPHEMERIS SUMMARY ================", flush=True)
    print(f"Target:              TIC 419729543 (Gaia DR3 4123867760473760384 / 4123867760497418752)", flush=True)
    print(f"Coordinates (J2000): RA = 266.74465 deg (17h 46m 58.72s), Dec = -16.59129 deg (-16d 35' 28.6\")", flush=True)
    print(f"Variable Type:       EA (Detached Eclipsing Binary; diluted in 52-pc triple)", flush=True)
    print(f"Period (P):          {p_final:.6f} days", flush=True)
    print(f"Epoch (BJD_TDB):     {t0_final + 2457000.0:.5f} (BTJD {t0_final:.5f})", flush=True)
    print(f"Primary Depth:       {np.mean(pri_depths)*100:.3f}% (~{ -2.5*np.log10(1 - np.mean(pri_depths)):.4f} mag in TESS)", flush=True)
    if sec_depths:
        print(f"Secondary Depth:     {np.mean(sec_depths)*100:.3f}% (~{ -2.5*np.log10(1 - np.mean(sec_depths)):.4f} mag in TESS)", flush=True)
    print(f"Primary Duration:    ~{dur_pri_hr:.2f} hours ({(dur_pri_hr/24.0)/p_final*100:.2f}% of period)", flush=True)
    print(f"Total Baseline:      {span:.1f} days ({len(pri_times)} primary + {len(sec_times)} secondary eclipses)", flush=True)
    print("=============================================================", flush=True)

    # Save clean VSX-ready phase-folded plot
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11, 4.2))
    ax1.scatter(ph, f, s=1.5, c="navy", alpha=0.35)
    ax1.set_xlabel(f"Orbital Phase (P = {p_final:.6f} d)")
    ax1.set_ylabel("Normalized TESS Flux")
    ax1.set_title(f"TIC 419729543 — Full Phase Curve (EA Eclipsing Binary)")

    ax2.scatter(ph_c[m_p] * p_final * 24, f[m_p], s=4, c="navy", alpha=0.5, label="Primary (Phase 0.0)")
    m_s = np.abs((ph - 0.5) * p_final) < 0.35
    ax2.scatter((ph[m_s] - 0.5) * p_final * 24, f[m_s], s=4, c="crimson", alpha=0.5, label="Secondary (Phase 0.5)")
    ax2.set_xlabel("Hours from Eclipse Center")
    ax2.set_ylabel("Normalized TESS Flux")
    ax2.set_title("Primary vs. Secondary Eclipse Overlay")
    ax2.legend(fontsize=8)

    plt.tight_layout()
    out_png = os.path.join(OUT_DIR, "tic_419729543_vsx_phase.png")
    plt.savefig(out_png, dpi=140)
    plt.close(fig)
    print(f"Saved VSX phase plot to {out_png}", flush=True)


if __name__ == "__main__":
    main()
