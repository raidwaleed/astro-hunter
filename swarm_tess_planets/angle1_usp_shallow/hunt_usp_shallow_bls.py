#!/usr/bin/env python3
"""
All-Angles Exoplanet Swarm — Angle 1: Ultra-Short-Period (USP) & Shallow Sub-Neptune BLS Hunt
Work dir: /Users/a2251/.gemini/antigravity/scratch/astro-hunter/swarm_tess_planets/angle1_usp_shallow/

Strategy:
- Bright fresh TESS Sectors 81–84 (Tmag < 11.5, Teff < 6800 K, R* < 2.0 Rsun, CROWDSAP > 0.85)
- Excludes all ExoFOP-TESS TOIs & cTOIs (live CSV download)
- Short-window 2-pass Savitzky-Golay detrending (0.45 d = 325 cadences) removing starspots while
  preserving 0.5–3.0 hr transits
- Fast Cython BLS down to P = 0.25–10.0 d, depth = 300–2500 ppm, folded SNR >= 7.5, >= 3 transits
- Leave-one-out consistency (rejects single-glitch aliases) & flat OOT phase-curve check (rejects rotators)
- Hardened vetting: |bkg_sig| < 3.0, SAP/PDC depth match (sap_sig >= 4.5, 0.45–1.85),
  odd/even match (<3.0 sig), no phase-0.5 secondary eclipse (<3.5 sig), mom_dr_sig < 4.0,
  Harvard SIMBAD exclusion, ESA Gaia DR3 (+ VizieR fallback), ExoFOP check,
  and inline TPF Out-minus-In centroid < 0.50 px (ON-TARGET).
- Gentle on MAST: max_workers=8, timeout=20s, incremental CSV save per sector.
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
from requests.adapters import HTTPAdapter
from astropy.io import fits
from astropy.wcs import WCS
from astropy.timeseries import BoxLeastSquares
from scipy.signal import savgol_filter
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

OUT_DIR = "/Users/a2251/.gemini/antigravity/scratch/astro-hunter/swarm_tess_planets/angle1_usp_shallow"
PLOT_DIR = os.path.join(OUT_DIR, "plots")
os.makedirs(PLOT_DIR, exist_ok=True)

SIMBAD_TAP = "https://simbad.harvard.edu/simbad/sim-tap/sync"
GAIA_ESA_TAP = "https://gea.esac.esa.int/tap-server/tap/sync"
VIZIER_TAP = "https://tapvizier.cds.unistra.fr/TAPVizieR/tap/sync"

SECTORS = [81, 82, 83, 84]
N_PER_SECTOR = 600  # 2,400 total fresh S81–S84 LCs
MAX_WORKERS = 8
FITS_TIMEOUT = 20

BAD_SIMBAD_OTYPES = {
    "EB*", "Algol", "betaLyr", "WUMa", "V*", "RR*", "Cep", "PulsV*",
    "Pl", "Planet", "CV*", "CataclyV*", "SB*", "LP*", "LPV*", "Mi*", "EllipVar",
}


def make_session(pool_size=12):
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
    print("[1/4] Fetching ExoFOP-TESS TOI & cTOI exclusion lists...", flush=True)
    known = set()
    for name, url in [
        ("TOI", "https://exofop.ipac.caltech.edu/tess/download_toi.php?sort=id&output=csv"),
        ("cTOI", "https://exofop.ipac.caltech.edu/tess/download_ctoi.php?sort=id&output=csv"),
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
        known.update(tics)
        print(f"    Loaded {len(tics)} {name} TIC IDs ({src}).", flush=True)
    known.update({419729543, 108882149, 140889464, 55602946, 269762258, 32431480})
    print(f"    Total excluded TOI/cTOI TICs: {len(known)}", flush=True)
    return known


def fetch_sector_list(sess, sector, kind="lc"):
    url = f"https://archive.stsci.edu/missions/tess/download_scripts/sector/tesscurl_sector_{sector}_{kind}.sh"
    try:
        r = sess.get(url, timeout=30)
        if r.status_code != 200:
            return {}
        pat = rf"(https://\S+tess\d+-s\d+-(\d+)-\d+-[a-z]_{kind}\.fits)"
        matches = re.findall(pat, r.text)
        return {int(tic_str): furl for furl, tic_str in matches}
    except Exception as e:
        print(f"    Warning: sector {sector} {kind} fetch failed ({e})", flush=True)
        return {}


def detrend_short_window(t, f, win_pts=325):
    """0.45-day (325 x 2-min) 2-pass Savitzky-Golay detrending preserving 0.5-3h transits."""
    f_norm = f / np.median(f)
    win = min(win_pts, (len(f_norm) // 5) | 1)
    if win >= 51:
        trend1 = savgol_filter(f_norm, window_length=win, polyorder=2)
        res1 = f_norm / trend1
        s1 = 1.4826 * np.median(np.abs(res1 - np.median(res1)))
        if s1 > 0:
            dip_mask = res1 < (1.0 - 3.0 * s1)
            if np.any(dip_mask) and np.sum(~dip_mask) > win:
                f_interp = np.interp(t, t[~dip_mask], f_norm[~dip_mask])
                trend = savgol_filter(f_interp, window_length=win, polyorder=2)
            else:
                trend = trend1
        else:
            trend = trend1
        flux = f_norm / trend
    else:
        flux = f_norm
    return flux


def bin_lc(t, f, dt_bin=6.0 / 1440.0):
    """Fast uniform 6-min binning for rapid coarse BLS periodogram."""
    bins = np.floor((t - t[0]) / dt_bin).astype(int)
    ub, inv = np.unique(bins, return_inverse=True)
    counts = np.bincount(inv)
    t_b = np.bincount(inv, weights=t) / counts
    f_b = np.bincount(inv, weights=f) / counts
    return t_b, f_b


def scan_one_target(sess, args):
    tic, furl, sector = args
    try:
        r = sess.get(furl, timeout=FITS_TIMEOUT)
        if r.status_code != 200:
            return None, False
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

            # Bright quiet uncrowded dwarf hosts: Tmag < 11.5, CROWDSAP > 0.85, Teff < 6800K, R* < 2.0 Rsun
            if not (np.isfinite(tmag) and tmag < 11.5):
                return None, False
            if not (np.isfinite(crowdsap) and crowdsap > 0.85):
                return None, False
            if not (np.isfinite(teff) and teff < 6800.0):
                return None, False
            if not (np.isfinite(rad) and rad < 2.0):
                return None, False

            cols = data.columns.names
            t = np.array(data["TIME"], dtype=float)
            pdc = np.array(data["PDCSAP_FLUX"], dtype=float)
            sap = np.array(data["SAP_FLUX"], dtype=float) if "SAP_FLUX" in cols else np.full_like(t, np.nan)
            bkg = np.array(data["SAP_BKG"], dtype=float) if "SAP_BKG" in cols else np.full_like(t, np.nan)
            q = np.array(data["QUALITY"], dtype=int)
            c1 = np.array(data["MOM_CENTR1"], dtype=float) if "MOM_CENTR1" in cols else np.full_like(t, np.nan)
            c2 = np.array(data["MOM_CENTR2"], dtype=float) if "MOM_CENTR2" in cols else np.full_like(t, np.nan)
    except Exception:
        return None, False

    good = np.isfinite(t) & np.isfinite(pdc) & np.isfinite(sap) & (q == 0) & (pdc > 0) & (sap > 0)
    t, pdc, sap, bkg, c1, c2 = t[good], pdc[good], sap[good], bkg[good], c1[good], c2[good]
    if len(t) < 5000:
        return None, True

    # Mask sector edges (+/-0.5d) and data gaps > 1h (+/-0.25d)
    dt = np.diff(t)
    gap_idx = np.where(dt > 0.04)[0]
    bad = np.zeros(len(t), dtype=bool)
    bad[t < t[0] + 0.50] = True
    bad[t > t[-1] - 0.50] = True
    for gi in gap_idx:
        bad[(t > t[gi] - 0.25) & (t < t[gi + 1] + 0.25)] = True

    flux = detrend_short_window(t, pdc, win_pts=325)
    t_c, f_c = t[~bad], flux[~bad]
    if len(t_c) < 4000:
        return None, True

    sigma = 1.4826 * np.median(np.abs(f_c - np.median(f_c)))
    if sigma <= 0 or sigma > 0.0014 or not np.isfinite(sigma):
        return None, True

    # Clip extreme positive flares (>4.5 sigma) before BLS
    pos_clip = f_c < (1.0 + 4.5 * sigma)
    t_bls, f_bls = t_c[pos_clip], f_c[pos_clip]

    # Step 1: Fast coarse BLS on 6-min binned LC (P = 0.25 - 10.0 d, dur = 0.5 - 3.0 hr)
    tb, fb = bin_lc(t_bls, f_bls, dt_bin=6.0 / 1440.0)
    if len(tb) < 1000:
        return None, True
    durs_d = np.array([0.5, 0.8, 1.2, 1.8, 2.5, 3.0]) / 24.0
    bls_coarse = BoxLeastSquares(tb, fb)
    periods_c = bls_coarse.autoperiod(durs_d, minimum_period=0.25, maximum_period=10.0, frequency_factor=2.5)
    if len(periods_c) > 25000:
        periods_c = np.geomspace(0.25, 10.0, 20000)
    res_c = bls_coarse.power(periods_c, durs_d)
    bi = int(np.argmax(res_c.power))
    p0 = float(res_c.period[bi])
    depth0 = float(res_c.depth[bi])
    if not (0.00022 <= depth0 <= 0.0032):
        return None, True

    # Quick coarse SNR gate before full 2-min refinement
    dur0 = float(res_c.duration[bi])
    t0_0 = float(res_c.transit_time[bi])
    ph0 = ((t_c - t0_0 + 0.5 * p0) % p0) - 0.5 * p0
    in0 = np.abs(ph0) <= 0.45 * dur0
    if np.sum(in0) < 25:
        return None, True
    snr0 = depth0 / (sigma / np.sqrt(np.sum(in0)))
    if snr0 < 6.8:
        return None, True

    # Step 2: Refine on full 2-min cadence around p0 (and check 2*p0 harmonic)
    bls_fine = BoxLeastSquares(t_bls, f_bls)
    p_grid = np.linspace(max(0.25, p0 * 0.99), min(10.0, p0 * 1.01), 400)
    durs_f = np.unique(np.clip([dur0 * 0.7, dur0 * 0.85, dur0, dur0 * 1.15, dur0 * 1.3], 0.4 / 24.0, min(3.2 / 24.0, p0 * 0.20)))
    res_f = bls_fine.power(p_grid, durs_f)
    bf = int(np.argmax(res_f.power))
    period_d = float(res_f.period[bf])
    t0 = float(res_f.transit_time[bf])
    dur_d = float(res_f.duration[bf])
    dur_hr = dur_d * 24.0

    # Fold 2-min PDCSAP light curve
    phase = ((t_c - t0 + 0.5 * period_d) % period_d) - 0.5 * period_d
    cycle = np.round((t_c - t0) / period_d).astype(int)
    in_tr = np.abs(phase) <= 0.45 * dur_d
    oot_tr = np.abs(phase) > 1.3 * dur_d
    if np.sum(in_tr) < 30 or np.sum(oot_tr) < 200:
        return None, True

    # Must have >= 3 distinct transits observed
    uniq_cycles = np.unique(cycle[in_tr])
    n_transits = len(uniq_cycles)
    if n_transits < 3:
        return None, True

    oot_med = float(np.median(f_c[oot_tr]))
    oot_sig = 1.4826 * float(np.median(np.abs(f_c[oot_tr] - oot_med)))
    if oot_sig <= 0:
        return None, True
    depth = float(oot_med - np.mean(f_c[in_tr]))
    # Strict Angle-1 depth range: 300 - 2500 ppm
    if not (0.00030 <= depth <= 0.00250):
        return None, True

    total_snr = depth / (oot_sig / np.sqrt(np.sum(in_tr)))
    if total_snr < 7.5:
        return None, True

    # Leave-one-out / individual transit consistency (rejects single-glitch aliases!)
    indiv_depths = []
    for cyc in uniq_cycles:
        mc = in_tr & (cycle == cyc)
        if np.sum(mc) >= 5:
            indiv_depths.append(float(oot_med - np.mean(f_c[mc])))
    if len(indiv_depths) < 3:
        return None, True
    if np.median(indiv_depths) < 0.40 * depth or np.max(indiv_depths) > 3.5 * depth:
        return None, True

    # Flat OOT phase curve check (rejects sinusoidal rotators / ellipsoidal variables!)
    oot_ph = phase[oot_tr] / period_d
    oot_fl = f_c[oot_tr]
    pbins = np.linspace(-0.5, 0.5, 21)
    bin_meds = []
    for b0, b1 in zip(pbins[:-1], pbins[1:]):
        mb = (oot_ph >= b0) & (oot_ph < b1)
        if np.sum(mb) >= 15:
            bin_meds.append(float(np.median(oot_fl[mb])))
    if len(bin_meds) >= 8:
        oot_phase_amp = max(bin_meds) - min(bin_meds)
        if oot_phase_amp > 0.70 * depth:
            return None, True
    else:
        oot_phase_amp = np.nan

    # U-shape check
    in_center = np.abs(phase) <= 0.15 * dur_d
    d_center = float(oot_med - np.mean(f_c[in_center])) if np.sum(in_center) >= 10 else depth
    v_ratio = d_center / depth if depth > 0 else 9.9
    if v_ratio > 1.55:
        return None, True

    # Odd vs Even depth check
    odd_m = in_tr & (cycle % 2 != 0)
    even_m = in_tr & (cycle % 2 == 0)
    if np.sum(odd_m) >= 10 and np.sum(even_m) >= 10:
        d_odd = float(oot_med - np.mean(f_c[odd_m]))
        d_even = float(oot_med - np.mean(f_c[even_m]))
        err_oe = oot_sig * np.hypot(1.0 / np.sqrt(np.sum(odd_m)), 1.0 / np.sqrt(np.sum(even_m)))
        odd_even_sig = abs(d_odd - d_even) / err_oe if err_oe > 0 else np.nan
        odd_even_frac = abs(d_odd - d_even) / max(abs(d_odd), abs(d_even), 1e-6)
        if odd_even_sig > 3.0 and odd_even_frac > 0.30:
            return None, True
    else:
        d_odd = d_even = depth
        odd_even_sig = np.nan

    # Phase-0.5 secondary eclipse check
    phase_sec = ((t_c - (t0 + 0.5 * period_d) + 0.5 * period_d) % period_d) - 0.5 * period_d
    in_sec = np.abs(phase_sec) <= 0.45 * dur_d
    if np.sum(in_sec) >= 15:
        d_sec = float(oot_med - np.mean(f_c[in_sec]))
        sec_snr = d_sec / (oot_sig / np.sqrt(np.sum(in_sec)))
        if sec_snr > 3.5 and d_sec > 0.30 * depth:
            return None, True
    else:
        d_sec, sec_snr = np.nan, np.nan

    # Folded SAP_FLUX confirmation
    sap_flux = detrend_short_window(t, sap, win_pts=325)
    sap_c = sap_flux[~bad]
    sap_med = float(np.median(sap_c[oot_tr]))
    sap_sig_oot = 1.4826 * float(np.median(np.abs(sap_c[oot_tr] - sap_med)))
    sap_depth = float(sap_med - np.mean(sap_c[in_tr]))
    sap_depth_sig = sap_depth / (sap_sig_oot / np.sqrt(np.sum(in_tr))) if sap_sig_oot > 0 else 0.0
    sap_pdc_ratio = sap_depth / depth if depth > 0 else 0.0
    if sap_depth_sig < 4.5 or not (0.45 <= sap_pdc_ratio <= 1.85):
        return None, True

    # Folded SAP_BKG check (|bkg_sig| < 3.0)
    bkg_c = bkg[~bad]
    valid_b = np.isfinite(bkg_c)
    in_b, oot_b = in_tr & valid_b, oot_tr & valid_b
    if np.sum(in_b) >= 15 and np.sum(oot_b) >= 100:
        bkg_med = float(np.median(bkg_c[oot_b]))
        bkg_sig_oot = 1.4826 * float(np.median(np.abs(bkg_c[oot_b] - bkg_med)))
        bkg_shift = float(np.median(bkg_c[in_b]) - bkg_med)
        bkg_sig = bkg_shift / (bkg_sig_oot / np.sqrt(np.sum(in_b))) if bkg_sig_oot > 0 else 0.0
    else:
        bkg_shift, bkg_sig = np.nan, np.nan
    if not np.isfinite(bkg_sig) or abs(bkg_sig) >= 3.0:
        return None, True

    # Folded Centroid shift check (mom_dr_sig < 4.0)
    c1_c, c2_c = c1[~bad], c2[~bad]
    valid_c = np.isfinite(c1_c) & np.isfinite(c2_c)
    in_cc, oot_cc = in_tr & valid_c, oot_tr & valid_c
    if np.sum(in_cc) >= 15 and np.sum(oot_cc) >= 100:
        dc1 = float(np.median(c1_c[in_cc]) - np.median(c1_c[oot_cc]))
        dc2 = float(np.median(c2_c[in_cc]) - np.median(c2_c[oot_cc]))
        s1 = 1.4826 * float(np.median(np.abs(c1_c[oot_cc] - np.median(c1_c[oot_cc])))) / np.sqrt(np.sum(in_cc))
        s2 = 1.4826 * float(np.median(np.abs(c2_c[oot_cc] - np.median(c2_c[oot_cc])))) / np.sqrt(np.sum(in_cc))
        mom_dr_px = float(np.hypot(dc1, dc2))
        mom_dr_sig = float(np.hypot(dc1 / s1, dc2 / s2)) if (s1 > 0 and s2 > 0) else np.nan
    else:
        mom_dr_px, mom_dr_sig = np.nan, np.nan
    if not np.isfinite(mom_dr_sig) or mom_dr_sig >= 4.0:
        return None, True

    rp_rearth = float(rad * np.sqrt(depth) * 109.076)
    regime = "USP" if period_d < 1.0 else "SHALLOW_SUBNEP"

    cand = {
        "tic": tic,
        "sector": sector,
        "regime": regime,
        "ra": ra,
        "dec": dec,
        "tmag": tmag,
        "teff": teff,
        "radius_rsun": rad,
        "crowdsap": crowdsap,
        "period_d": period_d,
        "epoch_btjd": t0,
        "duration_hr": dur_hr,
        "n_transits": n_transits,
        "depth_ppm": depth * 1e6,
        "sap_depth_ppm": sap_depth * 1e6,
        "sap_pdc_ratio": sap_pdc_ratio,
        "sap_depth_sig": sap_depth_sig,
        "rp_rearth": rp_rearth,
        "total_snr": total_snr,
        "oot_sigma_ppm": oot_sig * 1e6,
        "oot_phase_amp_ppm": oot_phase_amp * 1e6 if np.isfinite(oot_phase_amp) else np.nan,
        "v_ratio": v_ratio,
        "odd_depth_ppm": d_odd * 1e6,
        "even_depth_ppm": d_even * 1e6,
        "odd_even_sig": odd_even_sig,
        "sec_depth_ppm": d_sec * 1e6 if np.isfinite(d_sec) else np.nan,
        "sec_snr": sec_snr,
        "bkg_shift": bkg_shift,
        "bkg_sig": bkg_sig,
        "mom_dr_px": mom_dr_px,
        "mom_dr_sig": mom_dr_sig,
        "furl": furl,
        "exofop_url": f"https://exofop.ipac.caltech.edu/tess/target.php?id={tic}",
        "_lc": (t, flux, sap_flux, bkg, c1, c2, bad),
    }
    return cand, True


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
        return np.nan, np.nan, "NO_TPF_URL", np.nan, np.nan
    try:
        r = sess.get(tp_url, timeout=30)
        r.raise_for_status()
        with fits.open(BytesIO(r.content)) as hdul:
            data = hdul[1].data
            t = np.array(data["TIME"], dtype=float)
            flux_cube = np.array(data["FLUX"], dtype=float)
            q = np.array(data["QUALITY"], dtype=int)
            aperture = np.array(hdul[2].data, dtype=int)
            wcs = WCS(hdul[2].header)
    except Exception as e:
        return np.nan, np.nan, f"TPF_ERR:{str(e)[:20]}", np.nan, np.nan

    valid = np.isfinite(t) & (q == 0)
    t = t[valid]
    flux_cube = flux_cube[valid]

    p_d = cand["period_d"]
    t0 = cand["epoch_btjd"]
    dur_d = cand["duration_hr"] / 24.0
    phase = ((t - t0 + 0.5 * p_d) % p_d) - 0.5 * p_d
    in_tr = np.abs(phase) <= 0.45 * dur_d
    oot = (np.abs(phase) > 1.3 * dur_d) & (np.abs(phase) <= max(0.3 * p_d, 3.5 * dur_d))

    if np.sum(in_tr) < 10 or np.sum(oot) < 30:
        return np.nan, np.nan, "TOO_FEW_FRAMES", np.nan, np.nan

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

    ra_tgt, dec_tgt = cand["ra"], cand["dec"]
    tgt_col, tgt_row = wcs.all_world2pix([[ra_tgt, dec_tgt]], 0)[0]
    offset_px = float(np.hypot(cent_c - tgt_col, cent_r - tgt_row))

    ra_diff, dec_diff = wcs.all_pix2world([[cent_c, cent_r]], 0)[0]
    cosd = np.cos(np.radians(dec_tgt))
    offset_arcsec = float(np.hypot((ra_diff - ra_tgt) * cosd, dec_diff - dec_tgt) * 3600.0)
    flag = "ON-TARGET" if offset_px < 0.50 else "NEB"

    fig, axes = plt.subplots(1, 2, figsize=(11.5, 5.2))
    fig.suptitle(
        f"TIC {cand['tic']} (S{cand['sector']}, P={p_d:.5f}d) TPF Difference-Image | "
        f"Offset = {offset_px:.2f} px ({offset_arcsec:.1f}\") => {flag}",
        fontsize=10.5,
        fontweight="bold",
        color="darkgreen" if flag == "ON-TARGET" else "crimson",
    )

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
        ax.scatter([cent_c], [cent_r], marker="x", s=110, c="red", lw=2.0, label=f"Diff Peak ({offset_px:.2f} px)")
        ax.set_title(title, fontsize=9.5)
        ax.set_xlabel("TPF Column (px)")
        ax.set_ylabel("TPF Row (px)")
        ax.legend(fontsize=7.5, loc="upper right")

    plt.tight_layout(rect=[0, 0, 1, 0.93])
    plt.savefig(out_plot_path, dpi=150)
    plt.close(fig)
    return offset_px, offset_arcsec, flag, float(ra_diff), float(dec_diff)


def make_4panel_lc_plot(cand, out_path):
    t, pdc, sap, bkg, c1, c2, bad = cand["_lc"]
    t_c = t[~bad]
    pdc_c, sap_c, bkg_c = pdc[~bad], sap[~bad], bkg[~bad]
    c1_c = c1[~bad] - np.nanmedian(c1[~bad])
    c2_c = c2[~bad] - np.nanmedian(c2[~bad])

    tic = cand["tic"]
    p_d = cand["period_d"]
    t0 = cand["epoch_btjd"]
    dur_hr = cand["duration_hr"]
    win_hr = min(0.45 * p_d * 24.0, max(4.0, 3.5 * dur_hr))

    fig, axes = plt.subplots(2, 2, figsize=(13.5, 8.8))
    fig.suptitle(
        f"TIC {tic} [S{cand['sector']}, {cand['regime']}, P={p_d:.5f}d, {cand['n_transits']} transits] | "
        f"Tmag={cand['tmag']:.2f}, Teff={cand['teff']:.0f}K, R*={cand['radius_rsun']:.2f}Rs, Rp~{cand['rp_rearth']:.2f}Re\n"
        f"TPF: {cand.get('tpf_flag','N/A')} ({cand.get('tpf_offset_px', np.nan):.2f}px / {cand.get('tpf_offset_arcsec', np.nan):.1f}\") | "
        f"CROWDSAP={cand['crowdsap']:.3f} | RUWE={cand.get('gaia_ruwe', np.nan):.2f} | SIMBAD: {cand.get('simbad','N/A')} | ExoFOP: {cand.get('exofop_status','N/A')}",
        fontsize=9.0,
        fontweight="bold",
    )

    # Panel 1: Full detrended LC
    ax = axes[0, 0]
    ax.scatter(t_c, pdc_c, s=0.8, c="black", alpha=0.35)
    for k in range(int(np.floor((t_c.min() - t0) / p_d)), int(np.ceil((t_c.max() - t0) / p_d)) + 1):
        tk = t0 + k * p_d
        if t_c.min() <= tk <= t_c.max():
            ax.axvline(tk, color="crimson", lw=0.6, ls="--", alpha=0.55)
    ax.set_title(f"Full Detrended LC (0.45d win) | Depth={cand['depth_ppm']:.0f}ppm, SNR={cand['total_snr']:.1f}, T0={t0:.4f}", fontsize=8.8)
    ax.set_xlabel("Time (BTJD)", fontsize=8.5)
    ax.set_ylabel("Norm. PDCSAP Flux", fontsize=8.5)

    x_hr = (((t_c - t0 + 0.5 * p_d) % p_d) - 0.5 * p_d) * 24.0
    zm = np.abs(x_hr) <= win_hr
    step_hr = max(0.15, dur_hr / 10.0)
    bins = np.arange(-win_hr, win_hr + step_hr, step_hr)

    def _bin(x, y):
        bx, by = [], []
        for b0, b1 in zip(bins[:-1], bins[1:]):
            m = (x >= b0) & (x < b1)
            if np.sum(m) >= 3:
                bx.append(0.5 * (b0 + b1))
                by.append(np.median(y[m]))
        return bx, by

    # Panel 2: Phase-folded PDCSAP vs SAP
    ax = axes[0, 1]
    ax.scatter(x_hr[zm], pdc_c[zm], s=3, c="steelblue", alpha=0.25, label="PDCSAP 2-min")
    bx, by = _bin(x_hr[zm], pdc_c[zm])
    ax.plot(bx, by, c="crimson", lw=2.0, label="PDCSAP binned")
    bx_s, by_s = _bin(x_hr[zm], sap_c[zm])
    ax.plot(bx_s, by_s, c="darkorange", lw=1.6, ls="--", label="SAP binned")
    ax.axhline(1.0, color="gray", lw=0.8, ls=":")
    ax.axvspan(-0.5 * dur_hr, 0.5 * dur_hr, color="crimson", alpha=0.08)
    ax.set_title(
        f"Folded PDCSAP vs SAP | SAP={cand['sap_depth_ppm']:.0f}ppm ({cand['sap_depth_sig']:.1f}s, ratio={cand['sap_pdc_ratio']:.2f}), "
        f"V={cand['v_ratio']:.2f}, Odd/Even={cand['odd_even_sig']:.1f}s",
        fontsize=8.3,
    )
    ax.set_xlabel("Hours from Mid-Transit", fontsize=8.5)
    ax.set_ylabel("Normalized Flux", fontsize=8.5)
    ax.legend(fontsize=7.5, loc="lower right")

    # Panel 3: Folded SAP_BKG
    ax = axes[1, 0]
    ax.scatter(x_hr[zm], bkg_c[zm], s=3, c="darkgreen", alpha=0.35, label="SAP_BKG (e-/s)")
    bx_b, by_b = _bin(x_hr[zm], bkg_c[zm])
    ax.plot(bx_b, by_b, c="black", lw=1.5, label="Binned median")
    ax.axvspan(-0.5 * dur_hr, 0.5 * dur_hr, color="crimson", alpha=0.10, label="In-transit")
    ax.set_title(
        f"SAP_BKG: {cand['bkg_shift']:+.1f} e-/s ({cand['bkg_sig']:+.2f}s) | Sec@0.5={cand['sec_depth_ppm']:.0f}ppm ({cand['sec_snr']:.1f}s)",
        fontsize=8.5,
    )
    ax.set_xlabel("Hours from Mid-Transit", fontsize=8.5)
    ax.set_ylabel("SAP_BKG (e-/s)", fontsize=8.5)
    ax.legend(fontsize=7.5, loc="upper right")

    # Panel 4: Folded Centroids
    ax = axes[1, 1]
    ax.scatter(x_hr[zm], c1_c[zm], s=3, c="teal", alpha=0.35, label="dX (MOM_CENTR1)")
    ax.scatter(x_hr[zm], c2_c[zm], s=3, c="purple", alpha=0.35, label="dY (MOM_CENTR2)")
    ax.axvspan(-0.5 * dur_hr, 0.5 * dur_hr, color="crimson", alpha=0.10, label="In-transit")
    ax.axhline(0.0, color="gray", lw=0.8, ls=":")
    ax.set_title(f"Centroid Shift: dR={cand['mom_dr_px']:.4f} px ({cand['mom_dr_sig']:.2f}sig)", fontsize=8.8)
    ax.set_xlabel("Hours from Mid-Transit", fontsize=8.5)
    ax.set_ylabel("Centroid Residual (pixels)", fontsize=8.5)
    ax.legend(fontsize=7.5, loc="upper right")

    plt.tight_layout(rect=[0, 0, 1, 0.92])
    plt.savefig(out_path, dpi=150)
    plt.close(fig)


def main():
    t0 = time.time()
    sess = make_session(pool_size=12)
    known_tics = fetch_known_exofop_tics(sess)

    vetted_rows = []
    rejected_rows = []
    seen_tics = set()
    bright_count = 0
    vetted_csv = os.path.join(OUT_DIR, "vetted_usp_shallow.csv")
    rej_csv = os.path.join(OUT_DIR, "rejected_usp_shallow.csv")

    rng = np.random.default_rng(20268184)

    for sec in SECTORS:
        print(f"\n[SECTOR {sec}] Fetching LC index...", flush=True)
        lc_idx = fetch_sector_list(sess, sec, kind="lc")
        if not lc_idx:
            print(f"    Sector {sec} unavailable, skipping.", flush=True)
            continue
        fresh = [(tic, furl, sec) for tic, furl in lc_idx.items() if (tic not in known_tics) and (tic not in seen_tics)]
        n_pick = min(N_PER_SECTOR, len(fresh))
        sel_i = rng.choice(len(fresh), size=n_pick, replace=False)
        targets = [fresh[i] for i in sel_i]
        for tic, _, _ in targets:
            seen_tics.add(tic)

        print(
            f"    Scanning {len(targets)} S{sec} LCs with short-window BLS (P=0.25-10d, 300-2500ppm, Tmag<11.5, max_workers={MAX_WORKERS})...",
            flush=True,
        )
        sec_hits = []
        sec_bright = 0
        done = 0
        with ThreadPoolExecutor(max_workers=MAX_WORKERS) as ex:
            futs = [ex.submit(scan_one_target, sess, arg) for arg in targets]
            for fut in as_completed(futs):
                done += 1
                res, is_bright = fut.result()
                if is_bright:
                    sec_bright += 1
                    bright_count += 1
                if res is not None:
                    sec_hits.append(res)
                    print(
                        f"    [BLS-HIT] TIC {res['tic']} (S{sec}, {res['regime']}, P={res['period_d']:.5f}d, {res['n_transits']}tr, "
                        f"T={res['tmag']:.2f}, Teff={res['teff']:.0f}K, R={res['radius_rsun']:.2f}Rs, Rp={res['rp_rearth']:.2f}Re): "
                        f"PDC={res['depth_ppm']:.0f}ppm, SAP={res['sap_depth_ppm']:.0f}ppm({res['sap_depth_sig']:.1f}s), "
                        f"SNR={res['total_snr']:.1f}, OE={res['odd_even_sig']:.1f}s, Sec={res['sec_snr']:.1f}s, BKG={res['bkg_sig']:+.1f}s, dR={res['mom_dr_sig']:.1f}s",
                        flush=True,
                    )
                if done % 200 == 0:
                    print(
                        f"    ...S{sec}: {done}/{len(targets)} LCs ({sec_bright} bright quiet dwarfs, {time.time()-t0:.1f}s), {len(sec_hits)} raw hits",
                        flush=True,
                    )

        if not sec_hits:
            print(f"    S{sec}: {sec_bright} bright quiet dwarfs scanned -> 0 raw BLS hits.", flush=True)
            continue

        tp_idx = fetch_sector_list(sess, sec, kind="tp")
        for c in sec_hits:
            simbad_str, otype = query_simbad(sess, c["ra"], c["dec"])
            ruwe, gaia_g, n_bright, nb_str, gaia_df = query_gaia_dr3(sess, c["ra"], c["dec"])
            exofop_status = query_exofop_status(sess, c["tic"])

            c["simbad"] = simbad_str
            c["simbad_otype"] = otype
            c["simbad_clean"] = not (any(bo.lower() == otype.lower() for bo in BAD_SIMBAD_OTYPES) or ("EB" in otype))
            c["gaia_ruwe"] = ruwe
            c["gaia_gmag"] = gaia_g
            c["gaia_bright_nb"] = n_bright
            c["gaia_worst_nb"] = nb_str
            c["exofop_status"] = exofop_status

            tp_url = tp_idx.get(c["tic"], "")
            tpf_plot_path = os.path.join(PLOT_DIR, f"tic_{c['tic']}_s{sec}_tpf.png")
            offset_px, offset_as, tpf_flag, ra_diff, dec_diff = run_tpf_diff_image(sess, tp_url, c, gaia_df, tpf_plot_path)
            c["tpf_offset_px"] = offset_px
            c["tpf_offset_arcsec"] = offset_as
            c["tpf_flag"] = tpf_flag
            c["tpf_plot_path"] = tpf_plot_path if os.path.exists(tpf_plot_path) else ""

            lc_plot_path = os.path.join(PLOT_DIR, f"tic_{c['tic']}_s{sec}_lc.png")
            make_4panel_lc_plot(c, lc_plot_path)
            c["lc_plot_path"] = lc_plot_path

            row = {k: v for k, v in c.items() if k != "_lc"}
            is_exofop_clean = ("TOI=0,cTOI=0" in exofop_status) or ("ERR" in exofop_status)
            if (tpf_flag == "ON-TARGET") and c["simbad_clean"] and is_exofop_clean:
                vetted_rows.append(row)
                print(
                    f"    >>> [VETTED PASS] TIC {c['tic']} (S{sec}, {c['regime']}, P={c['period_d']:.5f}d, Rp={c['rp_rearth']:.2f}Re) | "
                    f"TPF={offset_px:.2f}px ({offset_as:.1f}\") | SIMBAD={simbad_str} | ExoFOP={exofop_status} | RUWE={ruwe:.2f}",
                    flush=True,
                )
            else:
                row["reject_reason"] = f"TPF={tpf_flag}({offset_px:.2f}px);SIMBAD={otype};ExoFOP={exofop_status}"
                rejected_rows.append(row)
                print(f"    --- [REJECTED] TIC {c['tic']} (S{sec}): {row['reject_reason']}", flush=True)

        pd.DataFrame(vetted_rows).to_csv(vetted_csv, index=False)
        if rejected_rows:
            pd.DataFrame(rejected_rows).to_csv(rej_csv, index=False)

    if not os.path.exists(vetted_csv):
        pd.DataFrame(vetted_rows).to_csv(vetted_csv, index=False)
    print(
        f"\n[DONE] Angle-1 USP & Shallow Sub-Neptune BLS Hunt finished in {time.time()-t0:.1f}s! "
        f"Checked {len(seen_tics)} LCs ({bright_count} bright quiet dwarfs) -> {len(vetted_rows)} VETTED ON-TARGET candidates "
        f"({len(rejected_rows)} rejected at TPF/SIMBAD/ExoFOP). Saved to {vetted_csv}",
        flush=True,
    )


if __name__ == "__main__":
    main()
