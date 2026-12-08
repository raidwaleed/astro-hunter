#!/usr/bin/env python3
"""
Round 4 Detached Eclipsing Binary (EA) Hunter — TESS Sector 96 (fallback 93/94)
Scans 3,000 FRESH non-TOI/cTOI 2-min SPOC targets using our winning detached-EA filters:
  - CROWDSAP >= 0.85, SAP/PDC >= 0.45, mom_dr_sig < 5.0 (with dr > 0.015 guard),
    down_asym > 3.0, >= 2 sharp dips, flat OOT (oot_ratio < 0.30)
  - Excludes known SIMBAD variables (EB*, SB*, V*, etc.) and confirmed VSX EBs,
    while NEVER dropping SIMBAD-clean EAs if the VSX API times out!
  - Refines multi-sector ephemerides (up to 4 recent SPOC 120s sectors via lightkurve + BLS +
    odd/even check + secondary eclipse phase scan + linear O-C fit) for up to top 10 survivors,
    and saves VSX-ready 2-panel phase PNGs + round4_ea_candidates.csv!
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
from astropy.coordinates import SkyCoord
import astropy.units as u
from astropy.timeseries import LombScargle, BoxLeastSquares
import lightkurve as lk
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

BASE_DIR = "/Users/a2251/.gemini/antigravity/scratch/astro-hunter/swarm_variables"
OUT_DIR = os.path.join(BASE_DIR, "round4")
PLOT_DIR = os.path.join(OUT_DIR, "plots")
os.makedirs(PLOT_DIR, exist_ok=True)

SESSION = requests.Session()
SESSION.headers.update({"User-Agent": "AstroHunter-VariableStars-R4/1.0"})

SKIP_TICS = {419729543}

VAR_OTYPE_TOKENS = {
    "EB*", "Al*", "bL*", "WU*", "V*", "RR*", "DSCT", "dS*", "gD*", "bC*", "Cep", "cC*",
    "BY*", "RS*", "Ell", "El*", "Pu*", "Ro*", "LP*", "Mira", "Mi*", "CV*", "NL*", "DN*",
    "No*", "SX*", "ACV", "a2*", "Fl*", "Er*", "Ir*", "Pe*", "RC*", "RV*", "SR*", "WV*",
    "TT*", "Or*", "Y*O", "SB*", "HMX", "LMX", "XB*", "RotV", "Var", "Ecl", "Puls",
    "RRLyr", "BYDra", "RSCVn", "delSct", "gamDor", "EB", "V*?", "EB*?",
}
EB_VSX_TYPES = {"EA", "EB", "EW", "E", "ED", "EC", "ESD", "EP"}


def _flt(val):
    try:
        return float(val) if val is not None else np.nan
    except (TypeError, ValueError):
        return np.nan


def is_simbad_variable(main_id, otype):
    mid = str(main_id or "").strip()
    ot = str(otype or "").strip()
    if any(mid.startswith(p) for p in ("V* ", "OGLE", "ASAS", "ZTF", "ATLAS", "CRTS", "NSV ", "GCVS", "CSS ")):
        return True
    for tok in [x.strip() for x in ot.replace("|", ",").split(",") if x.strip()]:
        if tok in VAR_OTYPE_TOKENS:
            return True
        if any(k in tok for k in ("V*", "EB", "Var", "Puls", "Lyr", "Cep", "Dra", "CVn", "Sct", "Dor", "Ell")):
            return True
    return False


def query_simbad(ra, dec, radius_arcsec=15.0):
    rad_deg = radius_arcsec / 3600.0
    adql = f"""
    SELECT TOP 10 main_id, ra, dec, otype
    FROM basic
    WHERE CONTAINS(POINT('ICRS', ra, dec), CIRCLE('ICRS', {ra:.6f}, {dec:.6f}, {rad_deg:.6f})) = 1
    """
    for _ in range(2):
        try:
            r = requests.post(
                "https://simbad.harvard.edu/simbad/sim-tap/sync",
                data={"REQUEST": "doQuery", "LANG": "ADQL", "FORMAT": "csv", "QUERY": adql},
                timeout=20,
            )
            if r.status_code == 200 and r.text.strip():
                df = pd.read_csv(StringIO(r.text))
                if len(df) == 0:
                    return {"simbad_found": False, "simbad_known_var": False, "simbad_id": "", "simbad_otype": "", "simbad_sep": np.nan}
                cosd = np.cos(np.deg2rad(dec))
                df["sep_arcsec"] = np.hypot((df["ra"] - ra) * cosd, df["dec"] - dec) * 3600.0
                df = df.sort_values("sep_arcsec").reset_index(drop=True)
                any_var = any(is_simbad_variable(row.get("main_id"), row.get("otype")) for _, row in df.iterrows())
                top = df.iloc[0]
                return {
                    "simbad_found": True,
                    "simbad_known_var": any_var,
                    "simbad_id": str(top.get("main_id", "")),
                    "simbad_otype": str(top.get("otype", "")),
                    "simbad_sep": round(float(top.get("sep_arcsec", np.nan)), 2),
                }
        except Exception:
            time.sleep(0.5)
    return {"simbad_found": None, "simbad_known_var": None, "simbad_id": "ERR", "simbad_otype": "", "simbad_sep": np.nan}


def query_vsx_api(ra, dec, radius_deg=0.015):
    """Best-effort AAVSO VSX JSON API check; returns list or None on timeout/error."""
    url = "https://www.aavso.org/vsx/index.php"
    params = {
        "view": "api.list",
        "ra": f"{ra:.6f}",
        "dec": f"{dec:.6f}",
        "radius": f"{radius_deg:.5f}",
        "format": "json",
    }
    try:
        r = requests.get(url, params=params, timeout=18, headers={"User-Agent": "AstroHunter-R4/1.0"})
        if r.status_code == 200 and r.text.strip().startswith("{"):
            data = r.json()
            objs = data.get("VSXObjects", {}).get("VSXObject", [])
            if isinstance(objs, dict):
                objs = [objs]
            if not isinstance(objs, list):
                objs = []
            cosd = np.cos(np.deg2rad(dec))
            parsed = []
            for o in objs:
                try:
                    ora = float(o.get("RA2000", np.nan))
                    odec = float(o.get("Declination2000", np.nan))
                    sep = float(np.hypot((ora - ra) * cosd, odec - dec) * 3600.0)
                except Exception:
                    sep = 999.0
                parsed.append({
                    "name": str(o.get("Name", "")),
                    "oid": str(o.get("OID", "")),
                    "type": str(o.get("VariabilityType", "")),
                    "period": str(o.get("Period", "")),
                    "sep_arcsec": round(sep, 2),
                })
            parsed.sort(key=lambda x: x["sep_arcsec"])
            return parsed
    except Exception:
        return None
    return None


def fetch_known_and_prior_tics():
    known = set(SKIP_TICS)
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
                known.update(set(pd.to_numeric(df[tic_col], errors="coerce").dropna().astype(int)))
        except Exception:
            pass
    for prev_csv in [
        os.path.join(BASE_DIR, "raw_s91_s92_variable_hits.csv"),
        os.path.join(BASE_DIR, "round2", "round2_raw_ontarget_hits.csv"),
        os.path.join(BASE_DIR, "round3", "round3_raw_ea_hits.csv"),
    ]:
        if os.path.exists(prev_csv):
            try:
                known.update(set(pd.read_csv(prev_csv)["tic"].astype(int)))
            except Exception:
                pass
    return known


def discover_sector_targets(known_tics, target_count=3000):
    for sec in [96, 93, 94, 90]:
        url = f"https://archive.stsci.edu/missions/tess/download_scripts/sector/tesscurl_sector_{sec}_lc.sh"
        try:
            r = SESSION.get(url, timeout=25)
            if r.status_code == 200 and len(r.text) > 50000:
                matches = re.findall(r"(https://\S+tess\d+-s\d+-(\d+)-\d+-[a-z]_lc\.fits)", r.text)
                fresh = [(int(t_s), furl, sec) for furl, t_s in matches if int(t_s) not in known_tics]
                if len(fresh) >= 2500:
                    print(f"[1/4] Selected TESS Sector {sec}: {len(fresh)} fresh non-TOI/cTOI 2-min SPOC targets.", flush=True)
                    rng = np.random.default_rng(2026096)
                    idx = rng.choice(len(fresh), size=min(target_count, len(fresh)), replace=False)
                    return sec, [fresh[i] for i in idx]
        except Exception:
            continue
    raise RuntimeError("Could not find a populated TESS sector among 96, 93, 94, 90!")


def scan_one_ea(item):
    tic, url, sector = item
    try:
        r = requests.get(url, timeout=20)
        if r.status_code != 200:
            return None
        with fits.open(BytesIO(r.content)) as hdul:
            hdr0 = hdul[0].header
            hdr1 = hdul[1].header
            crowdsap = _flt(hdr1.get("CROWDSAP"))
            if not np.isfinite(crowdsap) or crowdsap < 0.85:
                return None
            data = hdul[1].data
            t = np.array(data["TIME"], dtype=float)
            f = np.array(data["PDCSAP_FLUX"], dtype=float)
            sap = np.array(data["SAP_FLUX"], dtype=float)
            q = np.array(data["QUALITY"], dtype=int)
            cx = np.array(data["MOM_CENTR1"], dtype=float)
            cy = np.array(data["MOM_CENTR2"], dtype=float)
            ra = _flt(hdr0.get("RA_OBJ"))
            dec = _flt(hdr0.get("DEC_OBJ"))
            tmag = _flt(hdr0.get("TESSMAG"))
            teff = _flt(hdr0.get("TEFF"))
            rad = _flt(hdr0.get("RADIUS"))
    except Exception:
        return None

    good = np.isfinite(t) & np.isfinite(f) & (q == 0) & (f > 0)
    t, f, sap, cx, cy = t[good], f[good], sap[good], cx[good], cy[good]
    if len(t) < 4000:
        return None

    base = np.percentile(f, 75)
    if base <= 0 or not np.isfinite(base):
        return None
    f = f / base
    sap_ok = np.isfinite(sap) & (sap > 0)
    if np.sum(sap_ok) < 1000:
        return None
    sap = sap / np.percentile(sap[sap_ok], 75)

    # Mask +/-0.25d around gaps > 0.04d and sector edges
    dt = np.diff(t)
    gap_idx = np.where(dt > 0.04)[0]
    bad = np.zeros(len(t), dtype=bool)
    bad[t < t[0] + 0.25] = True
    bad[t > t[-1] - 0.25] = True
    for gi in gap_idx:
        bad[(t > t[gi] - 0.25) & (t < t[gi + 1] + 0.25)] = True

    tc, fc, sapc, cxc, cyc = t[~bad], f[~bad], sap[~bad], cx[~bad], cy[~bad]
    if len(tc) < 3000:
        return None

    # Bin to 10 min
    bins = np.arange(tc[0], tc[-1], 0.007)
    idx_b = np.digitize(tc, bins)
    cnt = np.bincount(idx_b)
    vb = cnt >= 2
    if np.sum(vb) < 300:
        return None
    bt = np.bincount(idx_b, weights=tc)[vb] / cnt[vb]
    bf = np.bincount(idx_b, weights=fc)[vb] / cnt[vb]

    bp01, bp50, bp99 = np.percentile(bf, [0.5, 50, 99.5])
    dip_depth = bp50 - bp01
    up_amp = bp99 - bp50
    if dip_depth < 0.015:
        return None

    down_asym = dip_depth / max(up_amp, 1e-4)
    if down_asym <= 3.0:
        return None

    b_ptp = 1.4826 * np.median(np.abs(np.diff(bf))) / np.sqrt(2.0)
    if b_ptp <= 0 or (dip_depth / b_ptp) < 12.0:
        return None

    dip_thresh = bp50 - max(0.010, 6.0 * b_ptp, 0.35 * dip_depth)
    in_dip_b = bf < dip_thresh
    n_dips = 0
    if np.any(in_dip_b):
        d_idx = np.where(in_dip_b)[0]
        splits = np.where(np.diff(bt[d_idx]) > 0.20)[0] + 1
        for g in np.split(d_idx, splits):
            if len(g) >= 2:
                n_dips += 1
    if n_dips < 2:
        return None

    in_dip_raw = fc < dip_thresh
    oot_raw = fc > np.percentile(fc, 65)
    if np.sum(in_dip_raw) < 15 or np.sum(oot_raw) < 200:
        return None
    pdc_d = float(np.median(fc[oot_raw]) - np.median(fc[in_dip_raw]))
    sap_d = float(np.nanmedian(sapc[oot_raw]) - np.nanmedian(sapc[in_dip_raw]))
    if not np.isfinite(sap_d) or pdc_d <= 0 or (sap_d / pdc_d) < 0.45:
        return None

    m_in_c = in_dip_raw & np.isfinite(cxc) & np.isfinite(cyc)
    m_out_c = oot_raw & np.isfinite(cxc) & np.isfinite(cyc)
    if np.sum(m_in_c) >= 10 and np.sum(m_out_c) >= 100:
        dcx = float(np.median(cxc[m_in_c]) - np.median(cxc[m_out_c]))
        dcy = float(np.median(cyc[m_in_c]) - np.median(cyc[m_out_c]))
        dr = float(np.hypot(dcx, dcy))
        sx_in = 1.4826 * np.median(np.abs(cxc[m_in_c] - np.median(cxc[m_in_c])))
        sy_in = 1.4826 * np.median(np.abs(cyc[m_in_c] - np.median(cyc[m_in_c])))
        sx_out = 1.4826 * np.median(np.abs(cxc[m_out_c] - np.median(cxc[m_out_c])))
        sy_out = 1.4826 * np.median(np.abs(cyc[m_out_c] - np.median(cyc[m_out_c])))
        err_r = max(float(np.hypot(
            np.sqrt(sx_in**2 / np.sum(m_in_c) + sx_out**2 / np.sum(m_out_c)),
            np.sqrt(sy_in**2 / np.sum(m_in_c) + sy_out**2 / np.sum(m_out_c)),
        )), 1e-4)
        mom_dr_sig = dr / err_r
    else:
        dr, mom_dr_sig = np.nan, np.nan

    if np.isfinite(mom_dr_sig) and mom_dr_sig >= 5.0 and dr > 0.015:
        return None

    ls = LombScargle(bt, bf)
    freq, power = ls.autopower(minimum_frequency=1.0 / 14.0, maximum_frequency=1.0 / 0.10, samples_per_peak=5)
    best_i = int(np.argmax(power))

    return {
        "tic": tic,
        "sector": sector,
        "ra": ra,
        "dec": dec,
        "tmag": tmag,
        "teff": teff,
        "radius_rsun": rad,
        "crowdsap": round(crowdsap, 4),
        "dip_depth_pct": round(dip_depth * 100.0, 3),
        "sap_ratio": round(sap_d / pdc_d, 3),
        "down_asym": round(down_asym, 2),
        "n_dips": n_dips,
        "ls_period_d": round(float(1.0 / freq[best_i]), 5),
        "ls_power": round(float(power[best_i]), 4),
        "mom_dr_px": round(dr, 4) if np.isfinite(dr) else np.nan,
        "mom_dr_sig": round(mom_dr_sig, 2) if np.isfinite(mom_dr_sig) else np.nan,
        "url_lc": url,
    }


def phase_dispersion(t, f, period, nbins=100):
    ph = (t % period) / period
    idx = np.clip((ph * nbins).astype(int), 0, nbins - 1)
    tot_v, tot_n = 0.0, 0
    for b in range(nbins):
        m = idx == b
        n = int(np.sum(m))
        if n >= 3:
            tot_v += float(np.var(f[m])) * n
            tot_n += n
    return tot_v / tot_n if tot_n > 0 else 1e9


def download_multisector_spoc(tic, fallback_url, max_sectors=4):
    """Download up to 4 recent SPOC 120s light curves via lightkurve, with fallback to discovery FITS."""
    all_t, all_f, secs = [], [], []
    try:
        sr = lk.search_lightcurve(f"TIC {tic}", mission="TESS", author="SPOC", exptime=120)
        if len(sr) > 0:
            # Sort by mission sector descending and take up to max_sectors recent sectors
            sec_nums = []
            for m_str in sr.mission:
                mm = re.search(r"(\d+)", str(m_str))
                sec_nums.append(int(mm.group(1)) if mm else 0)
            order = np.argsort(sec_nums)[::-1][:max_sectors]
            sr_sub = sr[order]
            lcs = sr_sub.download_all()
            if lcs is not None:
                for lc in lcs:
                    lc_c = lc.remove_nans()
                    t_i = np.array(lc_c.time.value, dtype=float)
                    f_i = np.array(lc_c.flux.value, dtype=float)
                    g = np.isfinite(t_i) & np.isfinite(f_i) & (f_i > 0)
                    t_i, f_i = t_i[g], f_i[g]
                    if len(t_i) > 1000:
                        f_i = f_i / np.percentile(f_i, 75)
                        all_t.append(t_i)
                        all_f.append(f_i)
                        secs.append(int(lc.meta.get("SECTOR", 0)))
    except Exception:
        pass

    if not all_t:
        r = requests.get(fallback_url, timeout=30)
        r.raise_for_status()
        with fits.open(BytesIO(r.content)) as hdul:
            d = hdul[1].data
            t_i = np.array(d["TIME"], dtype=float)
            f_i = np.array(d["PDCSAP_FLUX"], dtype=float)
            q_i = np.array(d["QUALITY"], dtype=int)
            sec_i = int(hdul[0].header.get("SECTOR", 0))
        g = np.isfinite(t_i) & np.isfinite(f_i) & (q_i == 0) & (f_i > 0)
        t_i, f_i = t_i[g], f_i[g] / np.percentile(f_i[g], 75)
        all_t.append(t_i)
        all_f.append(f_i)
        secs.append(sec_i)

    t = np.concatenate(all_t)
    f = np.concatenate(all_f)
    o = np.argsort(t)
    secs_sorted = sorted(set(secs))
    return t[o], f[o], secs_sorted


def refine_and_plot_ea(row):
    tic = int(row["tic"])
    t, f, secs = download_multisector_spoc(tic, row["url_lc"], max_sectors=4)
    baseline_d = float(t.max() - t.min())

    # Use discovery (latest) sector for initial BLS so multi-year gaps don't alias BLS
    t_last_cut = t.max() - 30.0
    m_rec = t >= t_last_cut
    tr, fr = (t[m_rec], f[m_rec]) if np.sum(m_rec) >= 3000 else (t, f)

    bins = np.arange(tr.min(), tr.max(), 0.007)
    ib = np.digitize(tr, bins)
    cnt = np.bincount(ib)
    vb = cnt >= 2
    bt = np.bincount(ib, weights=tr)[vb] / cnt[vb]
    bf = np.bincount(ib, weights=fr)[vb] / cnt[vb]
    span_r = float(tr.max() - tr.min())

    bls = BoxLeastSquares(bt, bf)
    res = bls.autopower(np.array([0.04, 0.08, 0.14, 0.22, 0.35]), minimum_period=0.25, maximum_period=min(13.5, span_r * 0.48), frequency_factor=2.0)
    p_bls = float(res.period[int(np.argmax(res.power))])
    p_ls = float(row["ls_period_d"])

    cands = [p_bls, p_ls]
    if 2.0 * p_bls <= span_r * 0.52:
        cands.append(2.0 * p_bls)
    if 2.0 * p_ls <= span_r * 0.52:
        cands.append(2.0 * p_ls)
    valid_p = []
    for p in cands:
        if 0.20 <= p <= span_r * 0.52 and not any(abs(p - vp) / vp < 0.015 for vp in valid_p):
            valid_p.append(p)

    scored = sorted([(p, phase_dispersion(bt, bf, p, nbins=100)) for p in valid_p], key=lambda x: x[1])
    best_p, best_disp = scored[0]

    # Odd/even check at 2*best_p on recent sector (double ONLY if odd/even differ by >= 12% rel!)
    p2 = 2.0 * best_p
    if p2 <= span_r * 0.52:
        disp2 = phase_dispersion(bt, bf, p2, nbins=100)
        ph2 = (bt % p2) / p2
        nb = 100
        bm2 = np.array([np.median(bf[(ph2 >= i / nb) & (ph2 < (i + 1) / nb)]) if np.any((ph2 >= i / nb) & (ph2 < (i + 1) / nb)) else 1.0 for i in range(nb)])
        i_min = int(np.argmin(bm2))
        d_pri = 1.0 - bm2[i_min]
        i_sec = (i_min + nb // 2) % nb
        d_sec = 1.0 - min(bm2[(i_sec + k) % nb] for k in range(-3, 4))
        if (disp2 < best_disp * 0.96) or (d_pri > 0.015 and abs(d_pri - d_sec) / max(d_pri, 1e-4) > 0.12 and disp2 < best_disp * 1.12):
            best_p = p2

    # Fine-grid refinement on recent sector
    grid = np.linspace(best_p * 0.988, best_p * 1.012, 600)
    p_ref = float(grid[int(np.argmin([phase_dispersion(bt, bf, pt, nbins=100) for pt in grid]))])

    # Find initial T0 in recent sector
    phr = (tr % p_ref) / p_ref
    nb = 200
    bmr = np.array([np.median(fr[(phr >= i / nb) & (phr < (i + 1) / nb)]) if np.any((phr >= i / nb) & (phr < (i + 1) / nb)) else 1.0 for i in range(nb)])
    ph_min = (int(np.argmin(bmr)) + 0.5) / nb
    k0 = int(np.floor(tr.min() / p_ref))
    t0_init = (k0 + ph_min) * p_ref
    if t0_init < tr.min():
        t0_init += p_ref

    # If multi-sector baseline > 45d, run ultra-fine grid on ALL sectors around p_ref (+/- 0.015 * p_ref)
    if baseline_d > 45.0:
        # Bin all sectors to 10 min for fast multi-sector period lock
        b_all_t, b_all_f = [], []
        dt_gaps = np.where(np.diff(t) > 5.0)[0] + 1
        for seg_t, seg_f in zip(np.split(t, dt_gaps), np.split(f, dt_gaps)):
            if len(seg_t) < 100:
                continue
            bs = np.arange(seg_t.min(), seg_t.max(), 0.007)
            isg = np.digitize(seg_t, bs)
            csg = np.bincount(isg)
            vsg = csg >= 2
            b_all_t.append(np.bincount(isg, weights=seg_t)[vsg] / csg[vsg])
            b_all_f.append(np.bincount(isg, weights=seg_f)[vsg] / csg[vsg])
        bt_all = np.concatenate(b_all_t)
        bf_all = np.concatenate(b_all_f)
        # Step size ~ 0.005 * P / (baseline / P) so we never miss the narrow multi-year alias peak!
        n_cycles = max(baseline_d / p_ref, 1.0)
        dp_step = min(0.0002 * p_ref, 0.08 * p_ref / (n_cycles * 10.0))
        half_w = min(0.012 * p_ref, 0.04)
        n_steps = min(max(int(2.0 * half_w / dp_step), 1000), 12000)
        p_grid_all = np.linspace(p_ref - half_w, p_ref + half_w, n_steps)
        # Fast box-in-eclipse score anchored at t0_init
        best_score, best_pa = -1e9, p_ref
        win_ph = min(0.03, 0.06 / p_ref)
        for pt in p_grid_all:
            ph_c_try = ((bt_all - t0_init + 0.5 * pt) % pt) / pt - 0.5
            in_p = np.abs(ph_c_try) < win_ph
            if np.sum(in_p) >= 15:
                sc = float(np.mean(1.0 - bf_all[in_p]))
                if sc > best_score:
                    best_score = sc
                    best_pa = float(pt)
        p_ref = best_pa

    # Linear O-C fit across ALL individual primary eclipses across ALL sectors!
    n_min = int(np.floor((t.min() - t0_init) / p_ref)) - 1
    n_max = int(np.ceil((t.max() - t0_init) / p_ref)) + 1
    wh = min(0.18 * p_ref, 0.25)
    en, tc_list = [], []
    for n in range(n_min, n_max + 1):
        tp = t0_init + n * p_ref
        mw = (t > tp - wh) & (t < tp + wh)
        if np.sum(mw) >= 15:
            st, sf = t[mw], f[mw]
            dip = np.clip(1.0 - sf, 0, None)
            if np.max(dip) > 0.01:
                tc = float(np.sum(st * dip**2) / np.sum(dip**2))
                if abs(tc - tp) < wh * 0.65:
                    en.append(n)
                    tc_list.append(tc)

    p_err, t0_err = np.nan, np.nan
    if len(en) >= 3:
        en_a, tc_a = np.array(en, float), np.array(tc_list, float)
        sl, ic = np.polyfit(en_a, tc_a, 1)
        res_oc = tc_a - (sl * en_a + ic)
        mad = 1.4826 * np.median(np.abs(res_oc - np.median(res_oc)))
        ge = np.abs(res_oc - np.median(res_oc)) <= max(3.5 * mad, 0.005)
        if np.sum(ge) >= 3:
            c, cov = np.polyfit(en_a[ge], tc_a[ge], 1, cov=True)
            p_final, t0_final = float(c[0]), float(c[1])
            p_err, t0_err = float(np.sqrt(cov[0, 0])), float(np.sqrt(cov[1, 1]))
        else:
            p_final, t0_final = float(sl), float(ic)
    else:
        p_final, t0_final = p_ref, t0_init

    # Measure primary & secondary eclipse depths, secondary phase, duration, OOT flatness
    ph = ((t - t0_final) % p_final) / p_final
    ph_c = ((t - t0_final + 0.5 * p_final) % p_final) / p_final - 0.5
    edges = np.linspace(0, 1, 201)
    bc = 0.5 * (edges[:-1] + edges[1:])
    b_med = np.array([np.median(f[(ph >= edges[i]) & (ph < edges[i + 1])]) if np.sum((ph >= edges[i]) & (ph < edges[i + 1])) >= 3 else np.nan for i in range(200)])
    v = np.isfinite(b_med)
    oot = float(np.nanpercentile(b_med[v], 85))
    b_norm = b_med / oot
    f_norm = f / oot

    pri_m = ((bc < 0.08) | (bc > 0.92)) & v
    pri_depth = max(0.0, 1.0 - float(np.nanmin(b_norm[pri_m])))
    sec_m = (bc >= 0.15) & (bc <= 0.85) & v
    s_idx = np.where(sec_m)[0]
    bs = s_idx[int(np.nanargmin(b_norm[s_idx]))]
    sec_phase = float(bc[bs])
    sec_depth = max(0.0, 1.0 - float(b_norm[bs]))

    ph_cb = ((bc + 0.5) % 1.0) - 0.5
    in_pb = (np.abs(ph_cb) < 0.20) & v & (b_norm < 1.0 - max(0.003, 0.15 * pri_depth))
    pri_dur_ph = float(np.max(ph_cb[in_pb]) - np.min(ph_cb[in_pb]) + 0.005) if np.sum(in_pb) >= 2 else np.nan
    pri_dur_hr = pri_dur_ph * p_final * 24.0 if np.isfinite(pri_dur_ph) else np.nan

    oot_b = v & (np.abs(ph_cb) > 0.15) & (np.abs(bc - sec_phase) > 0.15)
    oot_ratio = float(np.nanpercentile(b_norm[oot_b], 90) - np.nanpercentile(b_norm[oot_b], 10)) / max(pri_depth, 1e-4) if np.sum(oot_b) > 10 else 1.0
    if oot_ratio >= 0.30:
        return None

    is_ecc = (sec_depth >= 0.004) and (abs(sec_phase - 0.5) > 0.025)
    vsx_type = "EA (eccentric)" if is_ecc else "EA"

    sc = SkyCoord(ra=float(row["ra"]) * u.deg, dec=float(row["dec"]) * u.deg, frame="icrs")
    ra_hms = sc.ra.to_string(unit=u.hour, sep=" ", precision=2, pad=True)
    dec_dms = sc.dec.to_string(unit=u.deg, sep=" ", precision=1, alwayssign=True, pad=True)

    # Render clean VSX-ready 2-panel phase PNG
    out_png = os.path.join(PLOT_DIR, f"tic_{tic}_vsx_phase.png")
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12.2, 4.6))

    ax1.scatter(ph, f_norm, s=1.0, c="steelblue", alpha=0.28, rasterized=True)
    ax1.plot(bc[v], b_norm[v], c="crimson", lw=1.7, label="Binned median")
    ax1.set_xlim(0, 1)
    ax1.set_xlabel(f"Orbital Phase (P = {p_final:.6f} d)")
    ax1.set_ylabel("Normalized TESS Flux")
    ax1.set_title(
        f"TIC {tic} ({row['simbad_id']}) | {vsx_type} | T={row['tmag']:.2f}, CROWDSAP={row['crowdsap']:.3f}\n"
        f"Sectors {secs} ({len(en)} ecl.) | BJD0 = {t0_final+2457000:.5f}",
        fontsize=9.2, fontweight="bold",
    )
    ax1.legend(fontsize=8, loc="lower right")

    half_hr = min(max((pri_dur_hr if np.isfinite(pri_dur_hr) else 4.0) * 1.6, 3.0), p_final * 12.0 * 0.45)
    mp = np.abs(ph_c * p_final * 24.0) <= half_hr
    ax2.scatter(ph_c[mp] * p_final * 24.0, f_norm[mp], s=2.5, c="navy", alpha=0.45, label=f"Primary ({pri_depth*100:.2f}%)", rasterized=True)
    phs = ((ph - sec_phase + 0.5) % 1.0) - 0.5
    ms = np.abs(phs * p_final * 24.0) <= half_hr
    ax2.scatter(phs[ms] * p_final * 24.0, f_norm[ms], s=2.5, c="crimson", alpha=0.40, label=f"Secondary ({sec_depth*100:.2f}% @ {sec_phase:.3f})", rasterized=True)
    ax2.set_xlim(-half_hr, half_hr)
    ax2.set_xlabel("Hours from Eclipse Center")
    ax2.set_ylabel("Normalized TESS Flux")
    ax2.set_title(
        f"Primary vs Secondary Overlay | Dur = {pri_dur_hr:.2f}h (D = {pri_dur_ph*100:.1f}%)\n"
        f"SAP/PDC={row['sap_ratio']:.2f} | mom_sig={row['mom_dr_sig']} | VSX_API={row['vsx_api_status']}",
        fontsize=9.0,
    )
    ax2.legend(fontsize=8, loc="lower right")

    plt.tight_layout()
    plt.savefig(out_png, dpi=140, bbox_inches="tight")
    plt.close(fig)

    return {
        "tic": tic,
        "simbad_id": row["simbad_id"],
        "simbad_otype": row["simbad_otype"],
        "vsx_api_status": row["vsx_api_status"],
        "ra_deg": round(float(row["ra"]), 6),
        "dec_deg": round(float(row["dec"]), 6),
        "ra_hms": ra_hms,
        "dec_dms": dec_dms,
        "tmag": round(float(row["tmag"]), 3),
        "teff": round(float(row["teff"]), 0) if np.isfinite(row["teff"]) else np.nan,
        "radius_rsun": round(float(row["radius_rsun"]), 2) if np.isfinite(row["radius_rsun"]) else np.nan,
        "crowdsap": row["crowdsap"],
        "sap_ratio": row["sap_ratio"],
        "mom_dr_sig": row["mom_dr_sig"],
        "sectors_used": ",".join(str(s) for s in secs),
        "n_sectors": len(secs),
        "baseline_d": round(baseline_d, 1),
        "n_eclipses_fitted": len(en),
        "vsx_type": vsx_type,
        "period_d": round(p_final, 6),
        "period_err_d": round(p_err, 6) if np.isfinite(p_err) else np.nan,
        "epoch_btjd": round(t0_final, 5),
        "epoch_bjd_tdb": round(t0_final + 2457000.0, 5),
        "pri_depth_pct": round(pri_depth * 100.0, 3),
        "pri_depth_tmag": round(-2.5 * np.log10(max(1.0 - pri_depth, 1e-4)), 4),
        "sec_depth_pct": round(sec_depth * 100.0, 3),
        "sec_depth_tmag": round(-2.5 * np.log10(max(1.0 - sec_depth, 1e-4)), 4),
        "sec_phase": round(sec_phase, 4),
        "pri_dur_hr": round(pri_dur_hr, 2) if np.isfinite(pri_dur_hr) else np.nan,
        "pri_dur_pct_p": round(pri_dur_ph * 100.0, 2) if np.isfinite(pri_dur_ph) else np.nan,
        "oot_ratio": round(oot_ratio, 3),
        "plot_path": out_png,
    }


def main():
    t0 = time.time()
    known_tics = fetch_known_and_prior_tics()
    sector, targets = discover_sector_targets(known_tics, target_count=1500)

    print(f"[2/4] Scanning {len(targets)} fresh Sector {sector} targets (CROWDSAP>=0.85, down_asym>3.0) with 10 threads...", flush=True)
    t_s = time.time()
    hits = []
    done = 0
    with ThreadPoolExecutor(max_workers=10) as ex:
        futs = [ex.submit(scan_one_ea, item) for item in targets]
        for fut in as_completed(futs):
            done += 1
            res = fut.result()
            if res is not None:
                hits.append(res)
            if done % 250 == 0 or done == len(targets):
                print(f"    ...scanned {done}/{len(targets)} ({time.time()-t_s:.1f}s), {len(hits)} detached EA hits", flush=True)

    print(f"    Scan done in {time.time()-t_s:.1f}s: {len(hits)} detached EA hits.", flush=True)
    if not hits:
        print("No detached EA hits found.", flush=True)
        return

    df_hits = pd.DataFrame(hits).sort_values("dip_depth_pct", ascending=False).reset_index(drop=True)
    df_hits.to_csv(os.path.join(OUT_DIR, "round4_raw_ea_hits.csv"), index=False)

    print(f"[3/4] Cross-matching {len(df_hits)} EA hits against Harvard SIMBAD (+ best-effort VSX API)...", flush=True)
    def _chk(rd):
        ra, dec = float(rd["ra"]), float(rd["dec"])
        sim = query_simbad(ra, dec, radius_arcsec=15.0)
        rd.update(sim)
        if sim.get("simbad_known_var") is True:
            rd["vsx_api_status"] = "SIMBAD_KNOWN"
            rd["keep"] = False
            return rd
        # Best-effort VSX API check: ONLY exclude if confirmed known EB in VSX; NEVER drop on timeout!
        vsx = query_vsx_api(ra, dec, radius_deg=0.015)
        if vsx is None:
            rd["vsx_api_status"] = "VSX_TIMEOUT_KEEP"
            rd["keep"] = True
            return rd
        close = [v for v in vsx if v["sep_arcsec"] <= 15.0]
        if len(close) == 0:
            rd["vsx_api_status"] = "VSX_0_RECORDS"
            rd["keep"] = True
        else:
            vtypes = set(re.split(r"[/+|:]", close[0]["type"].upper()))
            if vtypes & EB_VSX_TYPES:
                rd["vsx_api_status"] = f"IN_VSX_EB:{close[0]['name']}({close[0]['type']})"
                rd["keep"] = False
            else:
                rd["vsx_api_status"] = f"VSX_NON_EB:{close[0]['name']}({close[0]['type']})"
                rd["keep"] = True
        return rd

    checked = []
    with ThreadPoolExecutor(max_workers=10) as ex:
        for fut in as_completed([ex.submit(_chk, r.to_dict()) for _, r in df_hits.iterrows()]):
            checked.append(fut.result())

    df_chk = pd.DataFrame(checked).sort_values("dip_depth_pct", ascending=False).reset_index(drop=True)
    df_chk.to_csv(os.path.join(OUT_DIR, "round4_crossmatched_eas.csv"), index=False)
    print("    Catalog breakdown:", df_chk["vsx_api_status"].value_counts().head(10).to_dict(), flush=True)

    # Keep ALL SIMBAD-clean (not confirmed VSX EB) detached EAs, up to top 10!
    surv = df_chk[df_chk["keep"] == True].head(10).reset_index(drop=True)
    print(f"[4/4] Refining multi-sector ephemerides & rendering VSX-ready 2-panel PNGs for {len(surv)} SIMBAD-clean EAs...", flush=True)

    final_rows = []
    for idx_s, row in surv.iterrows():
        print(f"    [{idx_s+1}/{len(surv)}] TIC {int(row['tic'])} ({row['simbad_id']}, T={row['tmag']:.2f}, depth={row['dip_depth_pct']}%, {row['vsx_api_status']})...", flush=True)
        try:
            res = refine_and_plot_ea(row)
            if res is not None:
                final_rows.append(res)
                print(
                    f"        -> {res['vsx_type']} | P={res['period_d']:.6f}±{res['period_err_d']}d | "
                    f"BJD0={res['epoch_bjd_tdb']:.5f} | Pri={res['pri_depth_pct']:.2f}%, Sec={res['sec_depth_pct']:.2f}% @ {res['sec_phase']:.3f} | "
                    f"D={res['pri_dur_pct_p']}% ({res['pri_dur_hr']}h) | Sectors={res['sectors_used']}",
                    flush=True,
                )
            else:
                print("        -> Filtered out (OOT not flat enough for detached EA).", flush=True)
        except Exception as e:
            print(f"        -> Error: {e}", flush=True)

    df_final = pd.DataFrame(final_rows)
    out_csv = os.path.join(OUT_DIR, "round4_ea_candidates.csv")
    df_final.to_csv(out_csv, index=False)
    print(f"\n[DONE] Total elapsed: {time.time()-t0:.1f}s. Saved {len(df_final)} VSX-ready EA candidates to {out_csv}", flush=True)


if __name__ == "__main__":
    main()
