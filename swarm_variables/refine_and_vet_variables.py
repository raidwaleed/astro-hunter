#!/usr/bin/env python3
"""
Multi-Sector (S91 + S92) Ephemeris Refinement, Vetting, and VSX-Ready Plotting
for top uncatalogued TESS variable star & eclipsing binary candidates.
"""

import os
import time
import warnings
from io import BytesIO, StringIO

warnings.filterwarnings("ignore")

import numpy as np
import pandas as pd
import requests
from astropy.io import fits
from astropy.timeseries import LombScargle, BoxLeastSquares
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

OUT_DIR = "/Users/a2251/.gemini/antigravity/scratch/astro-hunter/swarm_variables"
PLOT_DIR = os.path.join(OUT_DIR, "plots")
os.makedirs(PLOT_DIR, exist_ok=True)
IN_CSV = os.path.join(OUT_DIR, "uncatalogued_candidates.csv")

# Select top 15 diverse, highest-priority uncatalogued candidates
# (All 5 EA_CAND, 1 HB_CAND, 3 EB_EW_CAND, plus 6 cleanest PER_VAR_CAND)
TARGET_TICS = [
    114078350,   # EA_CAND, T=9.03, 18.0% depth
    114968229,   # EA_CAND, T=9.04, 12.6% depth
    163772030,   # EA_CAND, T=13.55, 20.3% depth
    196907008,   # EA_CAND, T=8.41, 1.46% depth
    108882149,   # EA_CAND, T=8.08, 6.18% depth (long-P!)
    207485592,   # HB_CAND, T=10.95
    117566590,   # EB_EW_CAND, T=12.99, 7.5% depth
    1427667489,  # EB_EW_CAND, T=11.13, 6.7% depth
    115365400,   # EB_EW_CAND, T=8.40, 5.5% depth
    201993910,   # PER_VAR, T=10.17, ls_power=0.969
    51450288,    # PER_VAR, T=9.77, ls_power=0.939
    112812656,   # PER_VAR, T=9.26, P~0.207d (EW/HADS?)
    413473689,   # PER_VAR, T=10.64, P~0.186d (EW/HADS?)
    194402192,   # PER_VAR, T=8.01, ls_power=0.873
    187633234,   # PER_VAR, T=11.27, P~3.391d
]


def download_sector_lc(url):
    r = requests.get(url, timeout=30)
    r.raise_for_status()
    with fits.open(BytesIO(r.content)) as hdul:
        data = hdul[1].data
        t = np.array(data["TIME"], dtype=float)
        f = np.array(data["PDCSAP_FLUX"], dtype=float)
        sap = np.array(data["SAP_FLUX"], dtype=float)
        q = np.array(data["QUALITY"], dtype=int)
        cx = np.array(data["MOM_CENTR1"], dtype=float)
        cy = np.array(data["MOM_CENTR2"], dtype=float)
    good = np.isfinite(t) & np.isfinite(f) & (q == 0) & (f > 0)
    t, f, sap, cx, cy = t[good], f[good], sap[good], cx[good], cy[good]
    # Normalize each sector by 75th percentile (robust against deep eclipses)
    base = np.percentile(f, 75)
    f = f / base
    sap_good = np.isfinite(sap) & (sap > 0)
    if np.any(sap_good):
        sap = sap / np.percentile(sap[sap_good], 75)
    else:
        sap = np.full_like(f, np.nan)
    # Center centroids per sector so S91 & S92 offsets don't mix
    cx = cx - np.nanmedian(cx)
    cy = cy - np.nanmedian(cy)
    return t, f, sap, cx, cy


def query_gaia_host_and_neighbors(ra, dec):
    adql = f"""
    SELECT source_id, ra, dec, parallax, phot_g_mean_mag, bp_rp, ruwe, teff_gspphot
    FROM gaia_dr3.gaia_source
    WHERE q3c_radial_query(ra, dec, {ra:.6f}, {dec:.6f}, 0.0117) = 't'
    ORDER BY phot_g_mean_mag ASC
    """
    out = {
        "gaia_source_id": "",
        "gaia_gmag": np.nan,
        "gaia_bp_rp": np.nan,
        "gaia_ruwe": np.nan,
        "gaia_dist_pc": np.nan,
        "gaia_teff": np.nan,
        "n_bright_neighbors_42": -1,
        "brightest_neighbor_info": "",
    }
    try:
        r = requests.post(
            "https://datalab.noirlab.edu/tap/sync",
            data={"REQUEST": "doQuery", "LANG": "ADQL", "FORMAT": "csv", "QUERY": adql},
            timeout=25,
        )
        if r.status_code == 200 and r.text.strip():
            df = pd.read_csv(StringIO(r.text))
            if len(df) > 0:
                cosd = np.cos(np.deg2rad(dec))
                df["sep_arcsec"] = np.hypot((df["ra"] - ra) * cosd, df["dec"] - dec) * 3600.0
                df = df.sort_values("sep_arcsec").reset_index(drop=True)
                host = df.iloc[0]
                out["gaia_source_id"] = str(int(host["source_id"]))
                out["gaia_gmag"] = round(float(host["phot_g_mean_mag"]), 3) if pd.notna(host["phot_g_mean_mag"]) else np.nan
                out["gaia_bp_rp"] = round(float(host["bp_rp"]), 3) if pd.notna(host["bp_rp"]) else np.nan
                out["gaia_ruwe"] = round(float(host["ruwe"]), 3) if pd.notna(host["ruwe"]) else np.nan
                if pd.notna(host["parallax"]) and float(host["parallax"]) > 0.05:
                    out["gaia_dist_pc"] = round(1000.0 / float(host["parallax"]), 1)
                out["gaia_teff"] = round(float(host["teff_gspphot"]), 0) if pd.notna(host["teff_gspphot"]) else np.nan
                if len(df) > 1 and pd.notna(host["phot_g_mean_mag"]):
                    others = df.iloc[1:]
                    bright = others[others["phot_g_mean_mag"] <= host["phot_g_mean_mag"] + 2.5].sort_values("phot_g_mean_mag")
                    out["n_bright_neighbors_42"] = int(len(bright))
                    if len(bright) > 0:
                        nb = bright.iloc[0]
                        out["brightest_neighbor_info"] = (
                            f"G={nb['phot_g_mean_mag']:.2f} @ {nb['sep_arcsec']:.1f}\""
                        )
                else:
                    out["n_bright_neighbors_42"] = 0
    except Exception as e:
        out["brightest_neighbor_info"] = f"ERR:{e}"
    return out


def bin_lc(t, f, dt=0.007):
    bins = np.arange(t.min(), t.max() + dt, dt)
    idx = np.digitize(t, bins)
    c = np.bincount(idx)
    v = c >= 2
    bt = np.bincount(idx, weights=t)[v] / c[v]
    bf = np.bincount(idx, weights=f)[v] / c[v]
    return bt, bf


def phase_dispersion(t, f, period, nbins=80):
    """Lower is cleaner phase-folded light curve (weighted within-bin scatter)."""
    ph = (t % period) / period
    idx = np.clip((ph * nbins).astype(int), 0, nbins - 1)
    tot_var = 0.0
    tot_n = 0
    for b in range(nbins):
        m = idx == b
        n = int(np.sum(m))
        if n >= 3:
            tot_var += float(np.var(f[m])) * n
            tot_n += n
    if tot_n == 0:
        return 1e9
    return tot_var / tot_n


def find_best_period_and_epoch(t, f, cand_class, ls_p_hint):
    bt, bf = bin_lc(t, f, dt=0.007)
    span = t.max() - t.min()

    # Run Lomb-Scargle on combined S91+S92 binned LC
    ls = LombScargle(bt, bf)
    freq, power = ls.autopower(minimum_frequency=1.0 / 26.0, maximum_frequency=1.0 / 0.08, samples_per_peak=10)
    p_ls = float(1.0 / freq[np.argmax(power)])

    cand_periods = [p_ls, 2.0 * p_ls, 0.5 * p_ls]
    if np.isfinite(ls_p_hint) and ls_p_hint > 0.08:
        cand_periods.extend([ls_p_hint, 2.0 * ls_p_hint])

    # Also run BLS for EA / EB candidates (much better for narrow detached eclipses!)
    if cand_class in ("EA_CAND", "EB_EW_CAND", "HB_CAND"):
        try:
            bls = BoxLeastSquares(bt, bf)
            durations = np.array([0.04, 0.08, 0.14, 0.22, 0.35])
            p_min = 0.25
            p_max = min(25.0, span * 0.48)
            res = bls.autopower(durations, minimum_period=p_min, maximum_period=p_max, frequency_factor=2.0)
            best_bls_i = int(np.argmax(res.power))
            p_bls = float(res.period[best_bls_i])
            cand_periods.extend([p_bls, 2.0 * p_bls, 0.5 * p_bls])
        except Exception:
            pass

    # Filter unique valid periods
    valid_p = []
    for p in cand_periods:
        if 0.08 <= p <= span * 0.6:
            if not any(abs(p - vp) / vp < 0.01 for vp in valid_p):
                valid_p.append(p)

    # Evaluate phase dispersion for each candidate period (and prefer 2*P if odd/even eclipses differ!)
    best_p = valid_p[0]
    best_disp = phase_dispersion(bt, bf, best_p, nbins=100)
    scored = []
    for p in valid_p:
        disp = phase_dispersion(bt, bf, p, nbins=100)
        scored.append((p, disp))
    scored.sort(key=lambda x: x[1])
    best_p, best_disp = scored[0]

    # Check if 2 * best_p has a significantly cleaner dispersion OR distinct odd/even depths
    p2 = 2.0 * best_p
    if p2 <= span * 0.55:
        disp2 = phase_dispersion(bt, bf, p2, nbins=100)
        # Check odd vs even minimum depths at 2*best_p
        ph2 = (bt % p2) / p2
        nb = 100
        b_med = np.array([np.median(bf[(ph2 >= i / nb) & (ph2 < (i + 1) / nb)]) if np.any((ph2 >= i / nb) & (ph2 < (i + 1) / nb)) else 1.0 for i in range(nb)])
        i_min = int(np.argmin(b_med))
        ph_min = (i_min + 0.5) / nb
        # Primary vs secondary depth around ph_min and ph_min+0.5
        d_pri = 1.0 - b_med[i_min]
        i_sec = (i_min + nb // 2) % nb
        sec_win = [b_med[(i_sec + k) % nb] for k in range(-3, 4)]
        d_sec = 1.0 - min(sec_win)
        # If odd and even dips differ by > 10% relative, or disp2 is better, use 2*best_p!
        if (disp2 < best_disp * 0.96) or (d_pri > 0.01 and abs(d_pri - d_sec) / max(d_pri, 1e-4) > 0.12 and disp2 < best_disp * 1.15):
            best_p = p2

    # Fine-grid refinement around best_p (+/- 1.5% in 2000 steps using phase dispersion on binned LC)
    p_lo = best_p * 0.985
    p_hi = best_p * 1.015
    grid = np.linspace(p_lo, p_hi, 800)
    disps = [phase_dispersion(bt, bf, p_try, nbins=100) for p_try in grid]
    p_ref = float(grid[int(np.argmin(disps))])

    # Second ultra-fine grid (+/- 0.002 * p_ref in 400 steps)
    grid2 = np.linspace(p_ref * 0.998, p_ref * 1.002, 400)
    disps2 = [phase_dispersion(bt, bf, p_try, nbins=120) for p_try in grid2]
    p_ref = float(grid2[int(np.argmin(disps2))])

    # Find initial Epoch T0 (minimum of binned phase curve mapped near median time)
    ph = (t % p_ref) / p_ref
    nb = 200
    b_med = np.array([np.median(f[(ph >= i / nb) & (ph < (i + 1) / nb)]) if np.any((ph >= i / nb) & (ph < (i + 1) / nb)) else 1.0 for i in range(nb)])
    ph_min = (int(np.argmin(b_med)) + 0.5) / nb
    # Pick a T0 near the start of Sector 91
    k0 = int(np.floor(t.min() / p_ref))
    t0_init = (k0 + ph_min) * p_ref
    if t0_init < t.min():
        t0_init += p_ref

    # Measure individual primary eclipse / minimum times across S91+S92 for linear O-C fit!
    n_min = int(np.floor((t.min() - t0_init) / p_ref)) - 1
    n_max = int(np.ceil((t.max() - t0_init) / p_ref)) + 1
    win_half = min(0.20 * p_ref, 0.30)

    epochs_n, times_c = [], []
    for n in range(n_min, n_max + 1):
        t_pred = t0_init + n * p_ref
        m = (t > t_pred - win_half) & (t < t_pred + win_half)
        if np.sum(m) >= 15:
            sub_t, sub_f = t[m], f[m]
            # Weighted centroid of bottom 30% of points in window
            thresh = np.percentile(sub_f, 35)
            deep = sub_f <= thresh
            if np.sum(deep) >= 5:
                w = np.clip(thresh - sub_f[deep], 0, None) ** 2
                if np.sum(w) > 0:
                    tc = float(np.sum(sub_t[deep] * w) / np.sum(w))
                    if abs(tc - t_pred) < win_half * 0.7:
                        epochs_n.append(n)
                        times_c.append(tc)

    p_err = np.nan
    if len(epochs_n) >= 3:
        # Robust linear fit (reject >3-sigma outliers once)
        en = np.array(epochs_n, dtype=float)
        tc_arr = np.array(times_c, dtype=float)
        slope, intercept = np.polyfit(en, tc_arr, 1)
        resid = tc_arr - (slope * en + intercept)
        mad = 1.4826 * np.median(np.abs(resid - np.median(resid)))
        good_e = np.abs(resid - np.median(resid)) <= max(3.5 * mad, 0.005)
        if np.sum(good_e) >= 3:
            coeffs, cov = np.polyfit(en[good_e], tc_arr[good_e], 1, cov=True)
            p_final = float(coeffs[0])
            t0_final = float(coeffs[1])
            p_err = float(np.sqrt(cov[0, 0]))
        else:
            p_final, t0_final = float(slope), float(intercept)
    else:
        p_final, t0_final = p_ref, t0_init

    return p_final, p_err, t0_final, len(epochs_n)


def measure_eclipse_and_classify(t, f, sap, cx, cy, period, t0):
    ph = ((t - t0) % period) / period  # [0, 1)
    ph_c = ((t - t0 + 0.5 * period) % period) / period - 0.5  # [-0.5, 0.5)

    # 200-bin median phase curve
    nb = 200
    edges = np.linspace(0, 1, nb + 1)
    centers = 0.5 * (edges[:-1] + edges[1:])
    b_med = np.full(nb, np.nan)
    b_sap = np.full(nb, np.nan)
    for i in range(nb):
        m = (ph >= edges[i]) & (ph < edges[i + 1])
        if np.sum(m) >= 3:
            b_med[i] = float(np.median(f[m]))
            if np.any(np.isfinite(sap[m])):
                b_sap[i] = float(np.nanmedian(sap[m]))

    valid = np.isfinite(b_med)
    # Out-of-eclipse baseline = 85th percentile of binned phase curve
    oot_level = float(np.nanpercentile(b_med[valid], 85))
    b_norm = b_med / oot_level
    f_norm = f / oot_level

    # Primary minimum near phase 0
    pri_mask_b = (centers < 0.08) | (centers > 0.92)
    pri_min_val = float(np.nanmin(b_norm[pri_mask_b & valid]))
    pri_depth = max(0.0, 1.0 - pri_min_val)

    # Secondary minimum: search phase [0.15, 0.85] for deepest dip! (Catches eccentric EBs!)
    sec_mask_b = (centers >= 0.15) & (centers <= 0.85) & valid
    sec_idx = np.where(sec_mask_b)[0]
    if len(sec_idx) > 0:
        best_s = sec_idx[int(np.nanargmin(b_norm[sec_idx]))]
        sec_phase = float(centers[best_s])
        sec_depth = max(0.0, 1.0 - float(b_norm[best_s]))
    else:
        sec_phase, sec_depth = 0.5, 0.0

    # Measure primary eclipse duration (where binned curve < 1 - 0.15 * pri_depth around phase 0)
    ph_c_b = ((centers + 0.5) % 1.0) - 0.5
    in_pri_b = (np.abs(ph_c_b) < 0.25) & valid & (b_norm < 1.0 - max(0.002, 0.15 * pri_depth))
    if np.sum(in_pri_b) >= 2:
        pri_dur_ph = float(np.max(ph_c_b[in_pri_b]) - np.min(ph_c_b[in_pri_b])) + (1.0 / nb)
        pri_dur_hr = pri_dur_ph * period * 24.0
    else:
        pri_dur_ph, pri_dur_hr = np.nan, np.nan

    # Measure secondary duration
    in_sec_b = (np.abs(centers - sec_phase) < 0.20) & valid & (b_norm < 1.0 - max(0.002, 0.15 * sec_depth))
    if sec_depth > 0.003 and np.sum(in_sec_b) >= 2:
        sec_dur_ph = float(np.max(centers[in_sec_b]) - np.min(centers[in_sec_b])) + (1.0 / nb)
        sec_dur_hr = sec_dur_ph * period * 24.0
    else:
        sec_dur_ph, sec_dur_hr = np.nan, np.nan

    # Check OOT flatness (fraction of phase bins within 15% of OOT level vs total depth)
    oot_bins = valid & (np.abs(ph_c_b) > 0.15) & (np.abs(centers - sec_phase) > 0.15)
    oot_range = float(np.nanpercentile(b_norm[oot_bins], 90) - np.nanpercentile(b_norm[oot_bins], 10)) if np.sum(oot_bins) > 10 else 0.0
    oot_ratio = oot_range / max(pri_depth, 1e-4)

    # Check SAP vs PDCSAP primary depth consistency
    if np.any(np.isfinite(b_sap)):
        sap_oot = float(np.nanpercentile(b_sap[np.isfinite(b_sap)], 85))
        sap_pri_min = float(np.nanmin(b_sap[pri_mask_b & np.isfinite(b_sap)]))
        sap_depth = max(0.0, 1.0 - sap_pri_min / sap_oot) if sap_oot > 0 else np.nan
    else:
        sap_depth = np.nan

    # Centroid shift in-primary-eclipse vs out-of-eclipse
    in_ecl = np.abs(ph_c) < min(0.04, (pri_dur_ph * 0.4) if np.isfinite(pri_dur_ph) else 0.03)
    out_ecl = (np.abs(ph_c) > 0.15) & (np.abs(ph - sec_phase) > 0.15)
    if np.sum(in_ecl) >= 10 and np.sum(out_ecl) >= 50:
        dcx = float(np.nanmedian(cx[in_ecl]) - np.nanmedian(cx[out_ecl]))
        dcy = float(np.nanmedian(cy[in_ecl]) - np.nanmedian(cy[out_ecl]))
        cshift_px = float(np.hypot(dcx, dcy))
    else:
        cshift_px = np.nan

    # Classify VSX type
    is_ecc = (sec_depth >= 0.004) and (abs(sec_phase - 0.5) > 0.025)
    if pri_depth >= 0.01 and oot_ratio < 0.25 and (np.isfinite(pri_dur_ph) and pri_dur_ph < 0.25):
        vsx_type = "EA (eccentric)" if is_ecc else "EA"
    elif pri_depth >= 0.02 and sec_depth >= 0.01:
        if abs(pri_depth - sec_depth) / max(pri_depth, 1e-4) < 0.25 and period < 0.7:
            vsx_type = "EW"
        elif oot_ratio >= 0.25:
            vsx_type = "EB"
        else:
            vsx_type = "EA (eccentric)" if is_ecc else "EA"
    elif period < 0.30 and pri_depth >= 0.02:
        vsx_type = "EW/HADS"
    else:
        vsx_type = "ROT/ELL"

    return {
        "vsx_type": vsx_type,
        "pri_depth_pct": round(pri_depth * 100.0, 3),
        "pri_depth_tmag": round(-2.5 * np.log10(max(1.0 - pri_depth, 1e-4)), 4),
        "sec_depth_pct": round(sec_depth * 100.0, 3),
        "sec_depth_tmag": round(-2.5 * np.log10(max(1.0 - sec_depth, 1e-4)), 4),
        "sec_phase": round(sec_phase, 4),
        "pri_dur_hr": round(pri_dur_hr, 2) if np.isfinite(pri_dur_hr) else np.nan,
        "pri_dur_pct_p": round(pri_dur_ph * 100.0, 2) if np.isfinite(pri_dur_ph) else np.nan,
        "sec_dur_hr": round(sec_dur_hr, 2) if np.isfinite(sec_dur_hr) else np.nan,
        "oot_ratio": round(oot_ratio, 3),
        "sap_pri_depth_pct": round(sap_depth * 100.0, 3) if np.isfinite(sap_depth) else np.nan,
        "cshift_px": round(cshift_px, 4) if np.isfinite(cshift_px) else np.nan,
        "f_norm": f_norm,
        "ph": ph,
        "ph_c": ph_c,
        "b_centers": centers,
        "b_norm": b_norm,
    }


def make_vsx_plot(tic, info, meas, t, out_png):
    fig = plt.figure(figsize=(12, 7.2))
    gs = fig.add_gridspec(2, 2, height_ratios=[1.0, 1.15], hspace=0.35, wspace=0.25)
    ax_full = fig.add_subplot(gs[0, :])
    ax_ph = fig.add_subplot(gs[1, 0])
    ax_zm = fig.add_subplot(gs[1, 1])

    f_norm = meas["f_norm"]
    ph = meas["ph"]
    ph_c = meas["ph_c"]
    P = info["period_d"]
    T0 = info["epoch_btjd"]

    # Panel 1: Full S91 + S92 light curve
    ax_full.scatter(t, f_norm, s=0.8, c="black", alpha=0.35, rasterized=True)
    ax_full.set_xlabel("Time (BTJD = BJD_TDB - 2457000)")
    ax_full.set_ylabel("Normalized TESS Flux")
    title = (
        f"TIC {tic} ({info['simbad_id']}) | {meas['vsx_type']} | Tmag={info['tmag']:.2f}, G={info['gaia_gmag']} | "
        f"P={P:.6f} d, BJD0={T0+2457000:.5f}"
    )
    ax_full.set_title(title, fontsize=10.5, fontweight="bold")

    # Panel 2: Full Phase-Folded Curve
    ax_ph.scatter(ph, f_norm, s=1.0, c="steelblue", alpha=0.25, rasterized=True)
    v = np.isfinite(meas["b_norm"])
    ax_ph.plot(meas["b_centers"][v], meas["b_norm"][v], c="crimson", lw=1.6, label="Binned median")
    ax_ph.set_xlim(0, 1)
    ax_ph.set_xlabel(f"Orbital Phase (P = {P:.6f} d)")
    ax_ph.set_ylabel("Normalized TESS Flux")
    ax_ph.set_title(
        f"Full Phase Curve | Pri={meas['pri_depth_pct']:.2f}% ({meas['pri_depth_tmag']:.3f}m), "
        f"Sec={meas['sec_depth_pct']:.2f}% @ ph={meas['sec_phase']:.3f}",
        fontsize=9,
    )
    ax_ph.legend(fontsize=8, loc="lower right")

    # Panel 3: Zoomed Primary vs Secondary Overlay (in hours from eclipse center)
    half_hr = min(max((meas["pri_dur_hr"] if np.isfinite(meas["pri_dur_hr"]) else 4.0) * 1.5, 3.0), P * 12.0 * 0.45)
    m_p = np.abs(ph_c * P * 24.0) <= half_hr
    ax_zm.scatter(ph_c[m_p] * P * 24.0, f_norm[m_p], s=2.5, c="navy", alpha=0.45, label="Primary (ph 0.0)", rasterized=True)

    sp = meas["sec_phase"]
    ph_s = ((ph - sp + 0.5) % 1.0) - 0.5
    m_s = np.abs(ph_s * P * 24.0) <= half_hr
    ax_zm.scatter(ph_s[m_s] * P * 24.0, f_norm[m_s], s=2.5, c="crimson", alpha=0.40, label=f"Secondary (ph {sp:.3f})", rasterized=True)
    ax_zm.set_xlim(-half_hr, half_hr)
    ax_zm.set_xlabel("Hours from Eclipse Center")
    ax_zm.set_ylabel("Normalized TESS Flux")
    ax_zm.set_title(
        f"Eclipse Zoom | Dur~{meas['pri_dur_hr']}h | SAP={meas['sap_pri_depth_pct']}% | cshift={meas['cshift_px']}px | nb42={info['n_bright_neighbors_42']}",
        fontsize=8.5,
    )
    ax_zm.legend(fontsize=8, loc="lower right")

    plt.savefig(out_png, dpi=140, bbox_inches="tight")
    plt.close(fig)


def main():
    t_start = time.time()
    df = pd.read_csv(IN_CSV)
    sub = df[df["tic"].isin(TARGET_TICS)].copy()
    # Preserve TARGET_TICS order
    order_map = {tic: i for i, tic in enumerate(TARGET_TICS)}
    sub["ord"] = sub["tic"].map(order_map)
    sub = sub.sort_values("ord").reset_index(drop=True)

    print(f"Refining & vetting {len(sub)} multi-sector (S91+S92) uncatalogued candidates...\n", flush=True)
    results = []

    for idx, row in sub.iterrows():
        tic = int(row["tic"])
        print(f"[{idx+1}/{len(sub)}] TIC {tic} ({row['simbad_id']}, {row['cand_class']}, Tmag={row['tmag']:.2f})...", flush=True)
        try:
            t1, f1, s1, cx1, cy1 = download_sector_lc(row["url_secondary"])
            t2, f2, s2, cx2, cy2 = download_sector_lc(row["url_primary"])
            t = np.concatenate([t1, t2])
            f = np.concatenate([f1, f2])
            sap = np.concatenate([s1, s2])
            cx = np.concatenate([cx1, cx2])
            cy = np.concatenate([cy1, cy2])
            o = np.argsort(t)
            t, f, sap, cx, cy = t[o], f[o], sap[o], cx[o], cy[o]
            baseline_d = float(t.max() - t.min())
        except Exception as e:
            print(f"    Download error: {e}", flush=True)
            continue

        p_final, p_err, t0_final, n_ecl = find_best_period_and_epoch(t, f, row["cand_class"], float(row["ls_period_d"]))
        meas = measure_eclipse_and_classify(t, f, sap, cx, cy, p_final, t0_final)
        gaia = query_gaia_host_and_neighbors(float(row["ra"]), float(row["dec"]))

        info = {
            "tic": tic,
            "simbad_id": str(row["simbad_id"]),
            "simbad_otype": str(row["simbad_otype"]),
            "ra_deg": round(float(row["ra"]), 6),
            "dec_deg": round(float(row["dec"]), 6),
            "tmag": round(float(row["tmag"]), 3),
            "gaia_source_id": gaia["gaia_source_id"],
            "gaia_gmag": gaia["gaia_gmag"],
            "gaia_bp_rp": gaia["gaia_bp_rp"],
            "gaia_ruwe": gaia["gaia_ruwe"],
            "gaia_dist_pc": gaia["gaia_dist_pc"],
            "gaia_teff": gaia["gaia_teff"],
            "n_bright_neighbors_42": gaia["n_bright_neighbors_42"],
            "brightest_neighbor_info": gaia["brightest_neighbor_info"],
            "sectors": "91,92",
            "baseline_d": round(baseline_d, 2),
            "n_eclipses_fitted": n_ecl,
            "vsx_type": meas["vsx_type"],
            "period_d": round(p_final, 6),
            "period_err_d": round(p_err, 6) if np.isfinite(p_err) else np.nan,
            "epoch_btjd": round(t0_final, 5),
            "epoch_bjd_tdb": round(t0_final + 2457000.0, 5),
            "pri_depth_pct": meas["pri_depth_pct"],
            "pri_depth_tmag": meas["pri_depth_tmag"],
            "sec_depth_pct": meas["sec_depth_pct"],
            "sec_depth_tmag": meas["sec_depth_tmag"],
            "sec_phase": meas["sec_phase"],
            "pri_dur_hr": meas["pri_dur_hr"],
            "pri_dur_pct_p": meas["pri_dur_pct_p"],
            "sec_dur_hr": meas["sec_dur_hr"],
            "oot_ratio": meas["oot_ratio"],
            "sap_pri_depth_pct": meas["sap_pri_depth_pct"],
            "cshift_px": meas["cshift_px"],
            "plot_path": os.path.join(PLOT_DIR, f"tic_{tic}_vsx_phase.png"),
        }

        make_vsx_plot(tic, info, meas, t, info["plot_path"])
        results.append(info)
        print(
            f"    -> {info['vsx_type']} | P={info['period_d']:.6f} +/- {info['period_err_d']} d | "
            f"Pri={info['pri_depth_pct']:.2f}% (SAP {info['sap_pri_depth_pct']}%) | "
            f"Sec={info['sec_depth_pct']:.2f}% @ ph={info['sec_phase']:.3f} | "
            f"Dur={info['pri_dur_hr']}h | cshift={info['cshift_px']}px | nb42={info['n_bright_neighbors_42']}",
            flush=True,
        )

    res_df = pd.DataFrame(results)
    out_csv = os.path.join(OUT_DIR, "refined_variable_candidates.csv")
    res_df.to_csv(out_csv, index=False)
    print(f"\nDone in {time.time()-t_start:.1f}s! Saved {len(res_df)} refined candidates to {out_csv}", flush=True)


if __name__ == "__main__":
    main()
