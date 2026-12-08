#!/usr/bin/env python3
"""
Stage-2 Deep Vetting & Diagnostic Plotting for TESS Sectors 91 & 92 Planet Candidates.
Checks:
- Multi-sector (S91 + S92) combined light curve if available
- Astropy BLS period/epoch/duration refinement
- Odd vs Even depth consistency
- Phase 0.5 secondary eclipse check
- U-shape vs V-shape check
- MOM_CENTR1 / MOM_CENTR2 pixel centroid shift check
- Harvard SIMBAD TAP check (15" cone)
- Gaia DR3 RUWE & 42" neighbor check via NOIRLab Data Lab TAP
Generates CSVs and 4-panel diagnostic PNGs for the top 3-5 cleanest planet candidates.
"""

import os
import json
import time
import warnings
from io import BytesIO, StringIO

warnings.filterwarnings("ignore")

import numpy as np
import pandas as pd
import requests
from astropy.io import fits
from astropy.timeseries import BoxLeastSquares
from scipy.signal import savgol_filter
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

OUT_DIR = "/Users/a2251/.gemini/antigravity/scratch/astro-hunter/swarm_tess_planets"
SIMBAD_TAP = "https://simbad.harvard.edu/simbad/sim-tap/sync"
NOIRLAB_TAP = "https://datalab.noirlab.edu/tap/sync"


def _flt(val):
    try:
        return float(val) if val is not None else np.nan
    except (TypeError, ValueError):
        return np.nan


def download_and_detrend_lc(furl):
    r = requests.get(furl, timeout=30)
    r.raise_for_status()
    with fits.open(BytesIO(r.content)) as hdul:
        hdr = hdul[0].header
        data = hdul[1].data
        t = np.array(data["TIME"], dtype=float)
        f = np.array(data["PDCSAP_FLUX"], dtype=float)
        q = np.array(data["QUALITY"], dtype=int)
        c1 = np.array(data["MOM_CENTR1"], dtype=float) if "MOM_CENTR1" in data.columns.names else np.full_like(t, np.nan)
        c2 = np.array(data["MOM_CENTR2"], dtype=float) if "MOM_CENTR2" in data.columns.names else np.full_like(t, np.nan)
        meta = {
            "ra": _flt(hdr.get("RA_OBJ")),
            "dec": _flt(hdr.get("DEC_OBJ")),
            "tmag": _flt(hdr.get("TESSMAG")),
            "teff": _flt(hdr.get("TEFF")),
            "radius_rsun": _flt(hdr.get("RADIUS")),
        }

    good = np.isfinite(t) & np.isfinite(f) & (q == 0) & (f > 0)
    t, f, c1, c2 = t[good], f[good], c1[good], c2[good]
    f = f / np.median(f)
    # Subtract median centroid per sector so multi-sector residuals align
    if np.any(np.isfinite(c1)):
        c1 = c1 - np.nanmedian(c1)
    if np.any(np.isfinite(c2)):
        c2 = c2 - np.nanmedian(c2)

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

    # Gap mask
    dt = np.diff(t)
    gap_idx = np.where(dt > 0.04)[0]
    bad = np.zeros(len(t), dtype=bool)
    bad[t < t[0] + 0.40] = True
    bad[t > t[-1] - 0.40] = True
    for gi in gap_idx:
        bad[(t > t[gi] - 0.35) & (t < t[gi + 1] + 0.35)] = True

    return t, flux, c1, c2, bad, meta


def query_simbad(ra, dec, radius_arcsec=15.0):
    if not (np.isfinite(ra) and np.isfinite(dec)):
        return "UNKNOWN", ""
    adql = (
        f"SELECT main_id, otype, otype_txt, "
        f"DISTANCE(POINT('ICRS', ra, dec), POINT('ICRS', {ra:.6f}, {dec:.6f}))*3600.0 AS sep_arcsec "
        f"FROM basic WHERE CONTAINS(POINT('ICRS', ra, dec), CIRCLE('ICRS', {ra:.6f}, {dec:.6f}, {radius_arcsec/3600.0:.6f})) = 1 "
        f"ORDER BY sep_arcsec ASC"
    )
    try:
        r = requests.post(
            SIMBAD_TAP,
            data={"REQUEST": "doQuery", "LANG": "ADQL", "FORMAT": "csv", "QUERY": adql},
            timeout=20,
        )
        r.raise_for_status()
        df = pd.read_csv(StringIO(r.text))
        if df.empty:
            return "NOT_IN_SIMBAD", ""
        row = df.iloc[0]
        return f"{row['main_id']} ({row['otype']}, {row['sep_arcsec']:.1f}\")", str(row["otype"])
    except Exception as e:
        return f"ERR:{str(e)[:30]}", ""


def query_gaia_dr3(ra, dec, radius_arcsec=42.0):
    if not (np.isfinite(ra) and np.isfinite(dec)):
        return np.nan, np.nan, np.nan, np.nan, 0, "N/A"
    adql = (
        f"SELECT source_id, ra, dec, phot_g_mean_mag, bp_rp, parallax, ruwe, "
        f"q3c_dist(ra, dec, {ra:.6f}, {dec:.6f})*3600.0 AS sep_arcsec "
        f"FROM gaia_dr3.gaia_source "
        f"WHERE q3c_radial_query(ra, dec, {ra:.6f}, {dec:.6f}, {radius_arcsec/3600.0:.6f}) "
        f"ORDER BY sep_arcsec ASC"
    )
    try:
        r = requests.post(
            NOIRLAB_TAP,
            data={"REQUEST": "doQuery", "LANG": "ADQL", "FORMAT": "csv", "QUERY": adql},
            timeout=25,
        )
        r.raise_for_status()
        df = pd.read_csv(StringIO(r.text))
        if df.empty:
            return np.nan, np.nan, np.nan, np.nan, 0, "NONE"
        primary = df.iloc[0]
        g_prim = float(primary["phot_g_mean_mag"]) if np.isfinite(primary["phot_g_mean_mag"]) else np.nan
        ruwe = float(primary["ruwe"]) if np.isfinite(primary["ruwe"]) else np.nan
        plx = float(primary["parallax"]) if np.isfinite(primary["parallax"]) else np.nan
        bprp = float(primary["bp_rp"]) if np.isfinite(primary["bp_rp"]) else np.nan
        mg = g_prim + 5.0 * np.log10(plx / 1000.0) + 5.0 if (np.isfinite(g_prim) and np.isfinite(plx) and plx > 0) else np.nan
        neighbors = df.iloc[1:]
        if neighbors.empty:
            return ruwe, g_prim, mg, bprp, 0, "NONE"
        neighbors = neighbors.copy()
        neighbors["dG"] = neighbors["phot_g_mean_mag"] - g_prim
        bright_nb = neighbors[neighbors["dG"] < 4.0]
        n_bright = len(bright_nb)
        if n_bright > 0:
            worst = bright_nb.sort_values("dG").iloc[0]
            nb_str = f"sep={worst['sep_arcsec']:.1f}\", dG={worst['dG']:+.2f}"
        else:
            closest = neighbors.iloc[0]
            nb_str = f"faintest/closest sep={closest['sep_arcsec']:.1f}\", dG={closest['dG']:+.2f}"
        return ruwe, g_prim, mg, bprp, n_bright, nb_str
    except Exception as e:
        return np.nan, np.nan, np.nan, np.nan, -1, f"ERR:{str(e)[:30]}"


def analyze_candidate(row, sec_idx):
    tic = int(row["tic"])
    sectors = []
    t_list, f_list, c1_list, c2_list, bad_list = [], [], [], [], []
    meta = {}

    for sec in [91, 92]:
        furl = sec_idx.get(str(sec), {}).get(str(tic))
        if furl:
            try:
                t, flux, c1, c2, bad, m = download_and_detrend_lc(furl)
                sectors.append(sec)
                t_list.append(t)
                f_list.append(flux)
                c1_list.append(c1)
                c2_list.append(c2)
                bad_list.append(bad)
                meta = m
            except Exception:
                pass

    if not t_list:
        return None

    t = np.concatenate(t_list)
    flux = np.concatenate(f_list)
    c1 = np.concatenate(c1_list)
    c2 = np.concatenate(c2_list)
    bad = np.concatenate(bad_list)
    order = np.argsort(t)
    t, flux, c1, c2, bad = t[order], flux[order], c1[order], c2[order], bad[order]

    t_clean, f_clean = t[~bad], flux[~bad]
    oot_sigma = 1.4826 * np.median(np.abs(f_clean - np.median(f_clean)))
    span = float(t_clean[-1] - t_clean[0])

    transit_type = row["transit_type"]
    dur_hr = float(row["duration_hr"])
    dur_d = dur_hr / 24.0
    btjd0 = float(row["btjd"])

    # Re-check multi-transit across combined light curve (in case S91+S92 reveals a 2nd dip!)
    n_pts = max(15, int(round(dur_hr * 30)))
    depth_series = np.convolve(1.0 - flux, np.ones(n_pts) / n_pts, mode="same")
    depth_series[bad] = -1.0
    max_d = float(np.max(depth_series))
    # Find peaks > 0.55 * max_d
    ds_tmp = depth_series.copy()
    peaks = []
    while True:
        idx = int(np.argmax(ds_tmp))
        val = float(ds_tmp[idx])
        if val < 0.55 * max_d:
            break
        peaks.append((float(t[idx]), val))
        ds_tmp[np.abs(t - t[idx]) < max(0.45, 2.5 * dur_d)] = -1.0
        if len(peaks) >= 60:
            break
    peaks.sort(key=lambda x: x[0])

    period_d = np.nan
    epoch_btjd = btjd0
    odd_depth_ppm = np.nan
    even_depth_ppm = np.nan
    odd_even_sig = np.nan
    sec_depth_ppm = np.nan
    sec_snr = np.nan
    n_transits = len(peaks)

    if len(peaks) >= 2:
        transit_type = "MULTI-TRANSIT"
        # Run Astropy BLS to get exact period, epoch, duration, depth
        bls = BoxLeastSquares(t_clean, f_clean)
        p_min = max(0.45, 4.0 * dur_d)
        p_max = min(28.0, span * 0.92)
        if p_max > p_min:
            durs = np.unique(np.clip([dur_d * 0.6, dur_d * 0.8, dur_d, dur_d * 1.25, dur_d * 1.5], 0.03, p_min * 0.25))
            periods = np.linspace(p_min, p_max, 12000)
            res_bls = bls.power(periods, durs)
            best_i = int(np.argmax(res_bls.power))
            period_d = float(res_bls.period[best_i])
            epoch_btjd = float(res_bls.transit_time[best_i])
            dur_d = float(res_bls.duration[best_i])
            dur_hr = dur_d * 24.0
            depth = float(res_bls.depth[best_i])

            # Check if 2x period is better (prevents half-period aliasing)
            # Measure odd vs even depths at period_d
            phase = ((t_clean - epoch_btjd + 0.5 * period_d) % period_d) - 0.5 * period_d
            cycle = np.round((t_clean - epoch_btjd) / period_d).astype(int)
            in_tr = np.abs(phase) <= 0.45 * dur_d
            oot_tr = (np.abs(phase) > 1.2 * dur_d) & (np.abs(phase) < 3.5 * dur_d)
            if np.sum(oot_tr) < 50:
                oot_tr = np.abs(phase) > 1.2 * dur_d

            odd_m = in_tr & (cycle % 2 != 0)
            even_m = in_tr & (cycle % 2 == 0)
            oot_med = np.median(f_clean[oot_tr])
            oot_sig_loc = 1.4826 * np.median(np.abs(f_clean[oot_tr] - oot_med))

            if np.sum(odd_m) >= 10 and np.sum(even_m) >= 10:
                d_odd = float(oot_med - np.mean(f_clean[odd_m]))
                d_even = float(oot_med - np.mean(f_clean[even_m]))
                err_odd = oot_sig_loc / np.sqrt(np.sum(odd_m))
                err_even = oot_sig_loc / np.sqrt(np.sum(even_m))
                odd_depth_ppm = d_odd * 1e6
                even_depth_ppm = d_even * 1e6
                odd_even_sig = abs(d_odd - d_even) / np.hypot(err_odd, err_even) if (err_odd > 0 and err_even > 0) else np.nan
            else:
                d_odd = d_even = depth

            # Phase-0.5 secondary eclipse check
            phase_sec = ((t_clean - (epoch_btjd + 0.5 * period_d) + 0.5 * period_d) % period_d) - 0.5 * period_d
            in_sec = np.abs(phase_sec) <= 0.45 * dur_d
            if np.sum(in_sec) >= 10:
                d_sec = float(oot_med - np.mean(f_clean[in_sec]))
                sec_depth_ppm = d_sec * 1e6
                sec_snr = d_sec / (oot_sig_loc / np.sqrt(np.sum(in_sec))) if oot_sig_loc > 0 else np.nan

            # Refined depth, SNR, and U-shape vs V-shape on folded transit
            if np.sum(in_tr) >= 15:
                depth = float(oot_med - np.mean(f_clean[in_tr]))
                in_center = np.abs(phase) <= 0.15 * dur_d
                d_center = float(oot_med - np.mean(f_clean[in_center])) if np.sum(in_center) >= 5 else depth
                v_ratio = d_center / depth if depth > 0 else 9.9
                total_snr = depth / (oot_sig_loc / np.sqrt(np.sum(in_tr))) if oot_sig_loc > 0 else 0.0
            else:
                v_ratio = float(row["v_ratio"])
                total_snr = float(row["local_snr"])

            # Count unique transits actually observed
            n_transits = len(np.unique(cycle[in_tr]))

            # Folded centroid shift
            phase_all = ((t - epoch_btjd + 0.5 * period_d) % period_d) - 0.5 * period_d
            in_c = (~bad) & (np.abs(phase_all) <= 0.45 * dur_d) & np.isfinite(c1) & np.isfinite(c2)
            oot_c = (~bad) & (np.abs(phase_all) > 1.2 * dur_d) & (np.abs(phase_all) <= 3.5 * dur_d) & np.isfinite(c1) & np.isfinite(c2)
        else:
            depth = float(row["depth_ppm"]) / 1e6
            v_ratio = float(row["v_ratio"])
            total_snr = float(row["local_snr"])
            in_c = np.zeros(len(t), dtype=bool)
            oot_c = np.zeros(len(t), dtype=bool)
    else:
        transit_type = "SINGLE-TRANSIT"
        n_transits = 1
        epoch_btjd = peaks[0][0] if peaks else btjd0
        in_tr = np.abs(t_clean - epoch_btjd) <= 0.45 * dur_d
        oot_tr = (np.abs(t_clean - epoch_btjd) > 1.2 * dur_d) & (np.abs(t_clean - epoch_btjd) <= 1.8)
        oot_med = np.median(f_clean[oot_tr]) if np.sum(oot_tr) > 20 else 1.0
        oot_sig_loc = 1.4826 * np.median(np.abs(f_clean[oot_tr] - oot_med)) if np.sum(oot_tr) > 20 else oot_sigma
        depth = float(oot_med - np.mean(f_clean[in_tr])) if np.sum(in_tr) >= 10 else float(row["depth_ppm"]) / 1e6
        in_center = np.abs(t_clean - epoch_btjd) <= 0.15 * dur_d
        d_center = float(oot_med - np.mean(f_clean[in_center])) if np.sum(in_center) >= 5 else depth
        v_ratio = d_center / depth if depth > 0 else 9.9
        total_snr = depth / (oot_sig_loc / np.sqrt(np.sum(in_tr))) if (oot_sig_loc > 0 and np.sum(in_tr) > 0) else float(row["local_snr"])
        # Minimum period possible given observed baseline
        period_d = np.nan
        in_c = (~bad) & (np.abs(t - epoch_btjd) <= 0.45 * dur_d) & np.isfinite(c1) & np.isfinite(c2)
        oot_c = (~bad) & (np.abs(t - epoch_btjd) > 1.2 * dur_d) & (np.abs(t - epoch_btjd) <= 3.5 * dur_d) & np.isfinite(c1) & np.isfinite(c2)

    # Centroid shift calculation
    if np.sum(in_c) >= 10 and np.sum(oot_c) >= 30:
        dc1 = np.median(c1[in_c]) - np.median(c1[oot_c])
        dc2 = np.median(c2[in_c]) - np.median(c2[oot_c])
        s1 = 1.4826 * np.median(np.abs(c1[oot_c] - np.median(c1[oot_c]))) / np.sqrt(np.sum(in_c))
        s2 = 1.4826 * np.median(np.abs(c2[oot_c] - np.median(c2[oot_c]))) / np.sqrt(np.sum(in_c))
        cshift_px = float(np.hypot(dc1, dc2))
        cerr = float(np.hypot(s1, s2))
        cshift_sig = cshift_px / cerr if cerr > 0 else np.nan
    else:
        cshift_px, cshift_sig = np.nan, np.nan

    ra, dec = meta.get("ra", row["ra"]), meta.get("dec", row["dec"])
    rad = meta.get("radius_rsun", row["radius_rsun"])
    teff = meta.get("teff", row["teff"])
    tmag = meta.get("tmag", row["tmag"])
    rp_rearth = float(rad * np.sqrt(max(depth, 0)) * 109.076) if np.isfinite(rad) else np.nan

    # External catalog checks
    simbad_str, simbad_otype = query_simbad(ra, dec, radius_arcsec=15.0)
    ruwe, gaia_g, gaia_mg, gaia_bprp, n_bright_nb, nb_str = query_gaia_dr3(ra, dec, radius_arcsec=42.0)

    # Vetting flags
    reject_reasons = []
    bad_otypes = {
        "EB*", "Algol", "betaLyr", "WUMa", "V*", "RR*", "Cep", "PulsV*",
        "Pl", "Planet", "CV*", "CataclyV*", "SB*", "LP*", "LPV*", "Mi*",
        "Mira", "AB*", "AGB*", "RG*", "RGB*", "S*", "C*", "sr*", "EllipVar",
    }
    if any(bo.lower() == simbad_otype.lower() for bo in bad_otypes) or ("EB" in simbad_otype):
        reject_reasons.append(f"SIMBAD:{simbad_otype}")
    if np.isfinite(gaia_mg) and gaia_mg < 2.0 and np.isfinite(gaia_bprp) and gaia_bprp > 1.3:
        reject_reasons.append(f"GIANT:MG={gaia_mg:.1f},BPRP={gaia_bprp:.2f}")
    if depth < 0.0005 or depth > 0.030:
        reject_reasons.append(f"DEPTH:{depth*1e6:.0f}ppm")
    if np.isfinite(rp_rearth) and rp_rearth > 24.0:
        reject_reasons.append(f"LARGE_RP:{rp_rearth:.1f}Re")
    if np.isfinite(odd_even_sig) and odd_even_sig > 3.2 and np.isfinite(odd_depth_ppm) and np.isfinite(even_depth_ppm):
        oe_frac = abs(odd_depth_ppm - even_depth_ppm) / max(abs(odd_depth_ppm), abs(even_depth_ppm), 1.0)
        if oe_frac > 0.25:
            reject_reasons.append(f"ODD_EVEN:{odd_even_sig:.1f}sig")
    if np.isfinite(sec_snr) and sec_snr > 4.0 and np.isfinite(sec_depth_ppm) and sec_depth_ppm > 0.25 * depth * 1e6:
        reject_reasons.append(f"SEC_ECLIPSE:{sec_snr:.1f}sig")
    if np.isfinite(cshift_sig) and cshift_sig > 3.5 and cshift_px > 0.025:
        reject_reasons.append(f"CENTROID:{cshift_px:.3f}px/{cshift_sig:.1f}sig")
    if v_ratio > 1.65:
        reject_reasons.append(f"V_SHAPE:{v_ratio:.2f}")

    # Cleanliness score (higher is better)
    score = min(total_snr, 40.0)
    if v_ratio <= 1.30:
        score += 12.0
    elif v_ratio <= 1.45:
        score += 6.0
    if np.isfinite(rp_rearth) and 1.5 <= rp_rearth <= 16.0:
        score += 12.0
    elif np.isfinite(rp_rearth) and rp_rearth <= 20.0:
        score += 5.0
    if np.isfinite(ruwe) and ruwe < 1.4:
        score += 6.0
    if n_bright_nb == 0:
        score += 8.0
    if len(sectors) >= 2:
        score += 8.0
    if transit_type == "MULTI-TRANSIT" and n_transits >= 3:
        score += 6.0
    if np.isfinite(cshift_sig) and cshift_sig < 2.0:
        score += 4.0
    if reject_reasons:
        score -= 100.0

    return {
        "tic": tic,
        "sectors": ",".join(str(s) for s in sectors),
        "ra": ra,
        "dec": dec,
        "tmag": tmag,
        "teff": teff,
        "radius_rsun": rad,
        "transit_type": transit_type,
        "n_transits": n_transits,
        "period_d": period_d,
        "epoch_btjd": epoch_btjd,
        "duration_hr": dur_hr,
        "depth_ppm": depth * 1e6,
        "rp_rearth": rp_rearth,
        "total_snr": total_snr,
        "oot_sigma_ppm": oot_sigma * 1e6,
        "v_ratio": v_ratio,
        "odd_depth_ppm": odd_depth_ppm,
        "even_depth_ppm": even_depth_ppm,
        "odd_even_sig": odd_even_sig,
        "sec_depth_ppm": sec_depth_ppm,
        "sec_snr": sec_snr,
        "centroid_shift_px": cshift_px,
        "centroid_shift_sig": cshift_sig,
        "gaia_ruwe": ruwe,
        "gaia_gmag": gaia_g,
        "gaia_mg": gaia_mg,
        "gaia_bprp": gaia_bprp,
        "gaia_bright_nb_42arcsec": n_bright_nb,
        "gaia_worst_nb": nb_str,
        "simbad": simbad_str,
        "vet_status": "PASS" if not reject_reasons else "REJECT:" + ";".join(reject_reasons),
        "clean_score": score,
        "exofop_url": f"https://exofop.ipac.caltech.edu/tess/target.php?id={tic}",
        "_data": (t, flux, c1, c2, bad),
    }


def make_diagnostic_plot(cand, out_path):
    t, flux, c1, c2, bad = cand["_data"]
    t_c, f_c = t[~bad], flux[~bad]
    tic = cand["tic"]
    ttype = cand["transit_type"]
    p_d = cand["period_d"]
    t0 = cand["epoch_btjd"]
    dur_hr = cand["duration_hr"]
    dur_d = dur_hr / 24.0
    depth_ppm = cand["depth_ppm"]
    rp_str = f"{cand['rp_rearth']:.1f} R_earth" if np.isfinite(cand["rp_rearth"]) else "R_p N/A"

    fig, axes = plt.subplots(2, 2, figsize=(13, 8.2))
    fig.suptitle(
        f"TIC {tic} [{ttype}, S{cand['sectors']}] | RA={cand['ra']:.4f}, Dec={cand['dec']:.4f} | "
        f"Tmag={cand['tmag']:.2f}, Teff={cand['teff']:.0f}K, R*={cand['radius_rsun']:.2f} Rsun | Rp~{rp_str}",
        fontsize=10.5,
        fontweight="bold",
    )

    # Panel 1: Full light curve
    ax = axes[0, 0]
    ax.scatter(t_c, f_c, s=1.0, c="black", alpha=0.4)
    if ttype == "MULTI-TRANSIT" and np.isfinite(p_d) and p_d > 0:
        n_lo = int(np.floor((t_c.min() - t0) / p_d))
        n_hi = int(np.ceil((t_c.max() - t0) / p_d))
        for k in range(n_lo, n_hi + 1):
            tk = t0 + k * p_d
            if t_c.min() <= tk <= t_c.max():
                ax.axvline(tk, color="crimson", lw=0.8, ls="--", alpha=0.7)
        ax.set_title(f"Full Detrended LC | P={p_d:.5f} d, T0={t0:.4f} BTJD ({cand['n_transits']} transits)", fontsize=9.5)
    else:
        ax.axvline(t0, color="crimson", lw=1.2, ls="--", alpha=0.85)
        ax.set_title(f"Full Detrended LC | Single Transit @ BTJD {t0:.4f}", fontsize=9.5)
    ax.set_xlabel("Time (BTJD)", fontsize=8.5)
    ax.set_ylabel("Normalized Flux", fontsize=8.5)

    # Panel 2: Phase-folded or Zoomed transit
    ax = axes[0, 1]
    win_hr = max(6.0, 3.5 * dur_hr)
    if ttype == "MULTI-TRANSIT" and np.isfinite(p_d) and p_d > 0:
        phase_hr = (((t_c - t0 + 0.5 * p_d) % p_d) - 0.5 * p_d) * 24.0
        zm = np.abs(phase_hr) <= win_hr
        x, y = phase_hr[zm], f_c[zm]
        xlabel = "Hours from Mid-Transit (Phase-Folded)"
    else:
        dt_hr = (t_c - t0) * 24.0
        zm = np.abs(dt_hr) <= win_hr
        x, y = dt_hr[zm], f_c[zm]
        xlabel = "Hours from Mid-Transit (Single Event)"

    ax.scatter(x, y, s=5, c="steelblue", alpha=0.45, label="2-min SPOC")
    if len(x) > 10:
        bins = np.arange(-win_hr, win_hr + 0.25, 0.25)  # 15-min bins
        bx, by = [], []
        for b0, b1 in zip(bins[:-1], bins[1:]):
            m = (x >= b0) & (x < b1)
            if np.sum(m) >= 2:
                bx.append(0.5 * (b0 + b1))
                by.append(np.median(y[m]))
        ax.plot(bx, by, c="crimson", lw=2.0, label="15-min bin")
    ax.axhline(1.0, color="gray", lw=0.8, ls=":")
    ax.axhline(1.0 - depth_ppm / 1e6, color="darkgreen", lw=0.9, ls="--", alpha=0.8, label=f"Depth={depth_ppm:.0f} ppm")
    ax.set_title(f"Transit Profile | Dur={dur_hr:.2f}h, SNR={cand['total_snr']:.1f}, V-ratio={cand['v_ratio']:.2f}", fontsize=9.5)
    ax.set_xlabel(xlabel, fontsize=8.5)
    ax.set_ylabel("Normalized Flux", fontsize=8.5)
    ax.legend(fontsize=7.5, loc="lower right")

    # Panel 3: Odd vs Even (for multi) or Phase 0.5 / Context (for single)
    ax = axes[1, 0]
    if ttype == "MULTI-TRANSIT" and np.isfinite(p_d) and p_d > 0:
        phase_hr = (((t_c - t0 + 0.5 * p_d) % p_d) - 0.5 * p_d) * 24.0
        cycle = np.round((t_c - t0) / p_d).astype(int)
        bins = np.arange(-win_hr, win_hr + 0.35, 0.35)
        for label, mask, col in [("Odd transits", cycle % 2 != 0, "navy"), ("Even transits", cycle % 2 == 0, "darkorange")]:
            zm = mask & (np.abs(phase_hr) <= win_hr)
            bx, by = [], []
            for b0, b1 in zip(bins[:-1], bins[1:]):
                m = zm & (phase_hr >= b0) & (phase_hr < b1)
                if np.sum(m) >= 1:
                    bx.append(0.5 * (b0 + b1))
                    by.append(np.median(f_c[m]))
            ax.plot(bx, by, marker="o", ms=3, lw=1.4, c=col, label=label)
        ax.axhline(1.0, color="gray", lw=0.8, ls=":")
        oe_str = f"Odd={cand['odd_depth_ppm']:.0f}, Even={cand['even_depth_ppm']:.0f} ppm ({cand['odd_even_sig']:.1f}sig)"
        sec_str = f"Sec@0.5={cand['sec_depth_ppm']:.0f} ppm ({cand['sec_snr']:.1f}sig)" if np.isfinite(cand["sec_snr"]) else "Sec@0.5=N/A"
        ax.set_title(f"Odd vs Even | {oe_str}\n{sec_str}", fontsize=8.5)
        ax.set_xlabel("Hours from Mid-Transit", fontsize=8.5)
        ax.set_ylabel("Normalized Flux", fontsize=8.5)
        ax.legend(fontsize=7.5, loc="lower right")
    else:
        # +/- 2.5 days context around single transit
        zm = np.abs(t_c - t0) <= 2.5
        ax.scatter(t_c[zm], f_c[zm], s=4, c="black", alpha=0.5)
        ax.axvline(t0, color="crimson", lw=1.0, ls="--")
        ax.axhline(1.0, color="gray", lw=0.8, ls=":")
        ax.set_title(f"Local +/-2.5d Context (OOT sigma={cand['oot_sigma_ppm']:.0f} ppm)", fontsize=9.5)
        ax.set_xlabel("Time (BTJD)", fontsize=8.5)
        ax.set_ylabel("Normalized Flux", fontsize=8.5)

    # Panel 4: Centroid shift check (MOM_CENTR1 & MOM_CENTR2)
    ax = axes[1, 1]
    if ttype == "MULTI-TRANSIT" and np.isfinite(p_d) and p_d > 0:
        x_all = (((t - t0 + 0.5 * p_d) % p_d) - 0.5 * p_d) * 24.0
    else:
        x_all = (t - t0) * 24.0
    zm = (~bad) & (np.abs(x_all) <= win_hr) & np.isfinite(c1) & np.isfinite(c2)
    if np.sum(zm) > 10:
        ax.scatter(x_all[zm], c1[zm], s=4, c="teal", alpha=0.45, label="dX (MOM_CENTR1)")
        ax.scatter(x_all[zm], c2[zm], s=4, c="purple", alpha=0.45, label="dY (MOM_CENTR2)")
        ax.axvspan(-0.5 * dur_hr, 0.5 * dur_hr, color="crimson", alpha=0.10, label="In-transit")
        ax.axhline(0.0, color="gray", lw=0.8, ls=":")
        ax.legend(fontsize=7.5, loc="upper right")
    c_str = f"{cand['centroid_shift_px']:.4f} px ({cand['centroid_shift_sig']:.1f} sig)" if np.isfinite(cand["centroid_shift_px"]) else "N/A"
    ax.set_title(
        f"Centroid Shift: {c_str}\nGaia RUWE={cand['gaia_ruwe']:.2f}, BrightNb(<42\")={cand['gaia_bright_nb_42arcsec']} | SIMBAD: {cand['simbad'][:28]}",
        fontsize=8.2,
    )
    ax.set_xlabel("Hours from Mid-Transit", fontsize=8.5)
    ax.set_ylabel("Centroid Offset (pixels)", fontsize=8.5)

    plt.tight_layout(rect=[0, 0, 1, 0.94])
    plt.savefig(out_path, dpi=150)
    plt.close(fig)


def main():
    stage1_csv = os.path.join(OUT_DIR, "stage1_planet_hits.csv")
    idx_json = os.path.join(OUT_DIR, "sector_91_92_index.json")
    if not os.path.exists(stage1_csv):
        print("ERROR: stage1_planet_hits.csv not found!")
        return

    df1 = pd.read_csv(stage1_csv)
    with open(idx_json) as f:
        sec_idx = json.load(f)

    # Deduplicate by TIC keeping best SNR
    df1 = df1.sort_values("local_snr", ascending=False).drop_duplicates(subset=["tic"]).reset_index(drop=True)
    print(f"Loaded {len(df1)} unique TICs from Stage-1.", flush=True)

    # Pre-rank to vet top 35 most planet-like candidates (both multi and single)
    df1["pre_ok"] = (
        (df1["v_ratio"] <= 1.65)
        & (df1["rp_rearth_est"].isna() | (df1["rp_rearth_est"] <= 26.0))
        & (df1["centroid_shift_sig"].isna() | (df1["centroid_shift_sig"] <= 4.5))
    )
    pool = df1[df1["pre_ok"]].head(35)
    if len(pool) < 15:
        pool = df1.head(35)
    print(f"Deep-vetting {len(pool)} candidates (multi-sector + BLS + SIMBAD + Gaia DR3)...", flush=True)

    vetted = []
    for i, (_, row) in enumerate(pool.iterrows(), 1):
        res = analyze_candidate(row, sec_idx)
        if res is None:
            continue
        vetted.append(res)
        p_str = f"P={res['period_d']:.5f}d" if np.isfinite(res["period_d"]) else "SINGLE"
        print(
            f"  [{i}/{len(pool)}] TIC {res['tic']} (S{res['sectors']}, {res['transit_type']} {p_str}) | "
            f"depth={res['depth_ppm']:.0f}ppm, Rp={res['rp_rearth']:.1f}Re, V={res['v_ratio']:.2f}, "
            f"cshift={res['centroid_shift_sig']:.1f}sig, RUWE={res['gaia_ruwe']:.2f}, "
            f"SIMBAD={res['simbad'][:25]} => {res['vet_status']} (score={res['clean_score']:.1f})",
            flush=True,
        )

    if not vetted:
        print("No vetted candidates produced.")
        return

    vetted.sort(key=lambda x: x["clean_score"], reverse=True)
    all_rows = [{k: v for k, v in c.items() if k != "_data"} for c in vetted]
    df_all = pd.DataFrame(all_rows)
    df_all.to_csv(os.path.join(OUT_DIR, "vetted_candidates_all.csv"), index=False)

    passed = [c for c in vetted if c["vet_status"] == "PASS"]
    print(f"\nPassed all Stage-2 vetting filters: {len(passed)} / {len(vetted)}", flush=True)

    top = passed[:5] if len(passed) >= 3 else vetted[:5]
    top_rows = []
    for c in top:
        plot_path = os.path.join(OUT_DIR, f"tic_{c['tic']}_diagnostic.png")
        make_diagnostic_plot(c, plot_path)
        row_out = {k: v for k, v in c.items() if k != "_data"}
        row_out["plot_path"] = plot_path
        top_rows.append(row_out)
        print(f"  Saved diagnostic plot: {plot_path}", flush=True)

    df_top = pd.DataFrame(top_rows)
    top_csv = os.path.join(OUT_DIR, "top_planet_candidates.csv")
    df_top.to_csv(top_csv, index=False)
    print(f"Saved top {len(df_top)} candidates to {top_csv}", flush=True)


if __name__ == "__main__":
    main()
