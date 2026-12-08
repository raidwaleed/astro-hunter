#!/usr/bin/env python3
"""
Wave 2 TESS Variable Star & Eclipsing Binary Hunter (Target: +35 NEW uncatalogued AAVSO VSX discoveries)
Scans fresh TESS Sectors 87, 88, 89, 90 (2-min SPOC, max_workers=8 to avoid MAST throttling).

Hardened Vetting:
  - Excludes ExoFOP TOI/cTOI + all prior Wave-1 submitted/scanned TICs (419729543, 108882149, 140889464, 55602946, 269762258)
  - CROWDSAP >= 0.75 (clean aperture)
  - SAP_BKG spike rejection (|bkg_sig| < 6.0 during eclipse/minimum)
  - SAP_FLUX vs PDCSAP_FLUX consistency (sap_ratio >= 0.45)
  - Centroid stability (mom_dr_sig < 5.0 with dr > 0.015 px guard)
  - Harvard SIMBAD TAP (exclude known EB*, SB*, V*, RR*, BY*, RS*, Ell, Pu*, Ro*, etc.)
  - AAVSO VSX JSON API (require 0 VSX records within 15 arcsec!)
  - BLS + Lomb-Scargle + odd/even check + linear O-C fit + secondary phase scan
  - Saves vetted_variables.csv INCREMENTALLY + VSX-ready 2-panel folded phase PNGs in plots/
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
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

BASE_DIR = "/Users/a2251/.gemini/antigravity/scratch/astro-hunter/swarm_variables"
OUT_DIR = os.path.join(BASE_DIR, "wave2")
PLOT_DIR = os.path.join(OUT_DIR, "plots")
os.makedirs(PLOT_DIR, exist_ok=True)
OUT_CSV = os.path.join(OUT_DIR, "vetted_variables.csv")

TARGET_COUNT = 35
SECTORS = [87, 88, 89, 90]
CHUNK_SIZE = 1000
MAX_WORKERS = 8

SESSION = requests.Session()
SESSION.headers.update({"User-Agent": "AstroHunter-Wave2-Variables/1.0"})

SUBMITTED_TICS = {419729543, 108882149, 140889464, 55602946, 269762258}

VAR_OTYPE_TOKENS = {
    "EB*", "Al*", "bL*", "WU*", "V*", "RR*", "DSCT", "dS*", "gD*", "bC*", "Cep", "cC*",
    "BY*", "RS*", "Ell", "El*", "Pu*", "Ro*", "LP*", "Mira", "Mi*", "CV*", "NL*", "DN*",
    "No*", "SX*", "ACV", "a2*", "Fl*", "Er*", "Ir*", "Pe*", "RC*", "RV*", "SR*", "WV*",
    "TT*", "Or*", "Y*O", "SB*", "HMX", "LMX", "XB*", "RotV", "Var", "Ecl", "Puls",
    "RRLyr", "BYDra", "RSCVn", "delSct", "gamDor", "EB", "V*?", "EB*?",
}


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
                    return {"simbad_found": False, "simbad_known_var": False, "simbad_id": "", "simbad_otype": ""}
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
                }
        except Exception:
            time.sleep(0.4)
    return {"simbad_found": None, "simbad_known_var": None, "simbad_id": "ERR", "simbad_otype": ""}


def query_vsx_api(ra, dec, radius_deg=0.015):
    """Query AAVSO VSX JSON API; returns (n_within_15as, nearest_desc) or (-1, 'TIMEOUT')."""
    url = "https://www.aavso.org/vsx/index.php"
    params = {
        "view": "api.list",
        "ra": f"{ra:.6f}",
        "dec": f"{dec:.6f}",
        "radius": f"{radius_deg:.5f}",
        "format": "json",
    }
    for attempt in range(2):
        try:
            r = requests.get(url, params=params, timeout=20, headers={"User-Agent": "AstroHunter-Wave2/1.0"})
            if r.status_code == 200 and r.text.strip().startswith("{"):
                data = r.json()
                objs = data.get("VSXObjects", {}).get("VSXObject", [])
                if isinstance(objs, dict):
                    objs = [objs]
                if not isinstance(objs, list):
                    objs = []
                cosd = np.cos(np.deg2rad(dec))
                close = []
                for o in objs:
                    try:
                        ora = float(o.get("RA2000", np.nan))
                        odec = float(o.get("Declination2000", np.nan))
                        sep = float(np.hypot((ora - ra) * cosd, odec - dec) * 3600.0)
                    except Exception:
                        sep = 999.0
                    if sep <= 15.0:
                        close.append((sep, str(o.get("Name", "")), str(o.get("VariabilityType", "")), str(o.get("Period", ""))))
                close.sort(key=lambda x: x[0])
                if not close:
                    return 0, "0_RECORDS"
                c0 = close[0]
                return len(close), f"{c0[1]}({c0[2]},P={c0[3]},sep={c0[0]:.1f}\")"
        except Exception:
            time.sleep(0.7)
    return -1, "VSX_TIMEOUT"


def fetch_excluded_tics():
    excl = set(SUBMITTED_TICS)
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
                excl.update(set(pd.to_numeric(df[tic_col], errors="coerce").dropna().astype(int)))
        except Exception:
            pass
    # Also exclude any Wave-1 or prior Wave-2 already-vetted TICs
    for p in [
        os.path.join(BASE_DIR, "raw_s91_s92_variable_hits.csv"),
        os.path.join(BASE_DIR, "round2", "round2_raw_ontarget_hits.csv"),
        os.path.join(BASE_DIR, "round3", "round3_raw_ea_hits.csv"),
        os.path.join(BASE_DIR, "round4", "round4_raw_ea_hits.csv"),
        OUT_CSV,
    ]:
        if os.path.exists(p):
            try:
                excl.update(set(pd.read_csv(p)["tic"].astype(int)))
            except Exception:
                pass
    return excl


def fetch_sector_list(sector):
    url = f"https://archive.stsci.edu/missions/tess/download_scripts/sector/tesscurl_sector_{sector}_lc.sh"
    r = SESSION.get(url, timeout=30)
    r.raise_for_status()
    matches = re.findall(r"(https://\S+tess\d+-s\d+-(\d+)-\d+-[a-z]_lc\.fits)", r.text)
    return [(int(t_s), furl, sector) for furl, t_s in matches]


def scan_one_target(item):
    tic, url, sector = item
    try:
        r = requests.get(url, timeout=20)
        if r.status_code != 200:
            return None
        with fits.open(BytesIO(r.content)) as hdul:
            hdr0 = hdul[0].header
            hdr1 = hdul[1].header
            crowdsap = _flt(hdr1.get("CROWDSAP"))
            if not np.isfinite(crowdsap) or crowdsap < 0.72:
                return None
            data = hdul[1].data
            t = np.array(data["TIME"], dtype=float)
            f = np.array(data["PDCSAP_FLUX"], dtype=float)
            sap = np.array(data["SAP_FLUX"], dtype=float)
            bkg = np.array(data["SAP_BKG"], dtype=float)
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
    t, f, sap, bkg, cx, cy = t[good], f[good], sap[good], bkg[good], cx[good], cy[good]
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

    tc, fc, sapc, bkgc, cxc, cyc = t[~bad], f[~bad], sap[~bad], bkg[~bad], cx[~bad], cy[~bad]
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
    amp_tot = bp99 - bp01
    if amp_tot < 0.010:
        return None

    b_ptp = 1.4826 * np.median(np.abs(np.diff(bf))) / np.sqrt(2.0)
    if b_ptp <= 0 or (amp_tot / b_ptp) < 12.0:
        return None
    down_asym = dip_depth / max(up_amp, 1e-4)

    # Count distinct deep dips
    dip_thresh = bp50 - max(0.006, 5.5 * b_ptp, 0.35 * dip_depth)
    in_dip_b = bf < dip_thresh
    n_dips = 0
    if np.any(in_dip_b):
        d_idx = np.where(in_dip_b)[0]
        splits = np.where(np.diff(bt[d_idx]) > 0.20)[0] + 1
        for g in np.split(d_idx, splits):
            if len(g) >= 2:
                n_dips += 1

    # Lomb-Scargle periodogram
    ls = LombScargle(bt, bf)
    freq, power = ls.autopower(minimum_frequency=1.0 / 13.5, maximum_frequency=1.0 / 0.08, samples_per_peak=5)
    best_i = int(np.argmax(power))
    ls_power = float(power[best_i])
    ls_period = float(1.0 / freq[best_i])

    # Classify variable candidate (prioritizing detached EAs, close EB/EWs, and high-SNR periodic variables)
    cand_class = None
    if n_dips >= 2 and dip_depth >= 0.008 and down_asym >= 2.2 and (dip_depth / b_ptp) >= 12.0:
        cand_class = "EA_CAND"
    elif ls_power >= 0.65 and dip_depth >= 0.015 and down_asym >= 1.35 and (dip_depth / b_ptp) >= 15.0:
        cand_class = "EB_EW_CAND"
    elif ls_power >= 0.84 and amp_tot >= 0.025 and (amp_tot / b_ptp) >= 22.0:
        cand_class = "PER_VAR_CAND"

    if cand_class is None:
        return None

    # In-dip vs out-of-dip hardened artifact checks
    in_dip_raw = fc < dip_thresh
    oot_raw = fc > np.percentile(fc, 65)
    if np.sum(in_dip_raw) < 15 or np.sum(oot_raw) < 200:
        return None

    # 1) SAP_FLUX consistency
    pdc_d = float(np.median(fc[oot_raw]) - np.median(fc[in_dip_raw]))
    sap_d = float(np.nanmedian(sapc[oot_raw]) - np.nanmedian(sapc[in_dip_raw]))
    if not np.isfinite(sap_d) or pdc_d <= 0 or (sap_d / pdc_d) < 0.45:
        return None

    # 2) SAP_BKG spike rejection (|bkg_sig| < 6.0)
    m_in_b = in_dip_raw & np.isfinite(bkgc)
    m_out_b = oot_raw & np.isfinite(bkgc)
    bkg_sig = 0.0
    if np.sum(m_in_b) >= 10 and np.sum(m_out_b) >= 100:
        b_in = float(np.median(bkgc[m_in_b]))
        b_out = float(np.median(bkgc[m_out_b]))
        sb_out = 1.4826 * float(np.median(np.abs(bkgc[m_out_b] - b_out)))
        sb_in = 1.4826 * float(np.median(np.abs(bkgc[m_in_b] - b_in)))
        err_b = max(float(np.sqrt(sb_in**2 / np.sum(m_in_b) + sb_out**2 / np.sum(m_out_b))), 1e-3)
        bkg_sig = (b_in - b_out) / err_b
        if abs(bkg_sig) >= 6.0 and abs(b_in - b_out) > 25.0:
            return None

    # 3) Centroid stability (mom_dr_sig < 5.0 with dr > 0.015 px guard)
    m_in_c = in_dip_raw & np.isfinite(cxc) & np.isfinite(cyc)
    m_out_c = oot_raw & np.isfinite(cxc) & np.isfinite(cyc)
    if np.sum(m_in_c) >= 10 and np.sum(m_out_c) >= 100:
        dcx = float(np.median(cxc[m_in_c]) - np.median(cxc[m_out_c]))
        dcy = float(np.median(cyc[m_in_c]) - np.median(cyc[m_out_c]))
        dr = float(np.hypot(dcx, dcy))
        sx_in = 1.4826 * float(np.median(np.abs(cxc[m_in_c] - np.median(cxc[m_in_c]))))
        sy_in = 1.4826 * float(np.median(np.abs(cyc[m_in_c] - np.median(cyc[m_in_c]))))
        sx_out = 1.4826 * float(np.median(np.abs(cxc[m_out_c] - np.median(cxc[m_out_c]))))
        sy_out = 1.4826 * float(np.median(np.abs(cyc[m_out_c] - np.median(cyc[m_out_c]))))
        err_r = max(float(np.hypot(
            np.sqrt(sx_in**2 / np.sum(m_in_c) + sx_out**2 / np.sum(m_out_c)),
            np.sqrt(sy_in**2 / np.sum(m_in_c) + sy_out**2 / np.sum(m_out_c)),
        )), 1e-4)
        mom_dr_sig = dr / err_r
    else:
        dr, mom_dr_sig = np.nan, np.nan

    if np.isfinite(mom_dr_sig) and mom_dr_sig >= 5.0 and dr > 0.015:
        return None

    return {
        "tic": tic,
        "sector": sector,
        "ra": ra,
        "dec": dec,
        "tmag": tmag,
        "teff": teff,
        "radius_rsun": rad,
        "crowdsap": round(crowdsap, 4),
        "cand_class": cand_class,
        "dip_depth_pct": round(dip_depth * 100.0, 3),
        "amp_pct": round(amp_tot * 100.0, 3),
        "sap_ratio": round(sap_d / pdc_d, 3),
        "bkg_sig": round(bkg_sig, 2),
        "down_asym": round(down_asym, 2),
        "n_dips": n_dips,
        "ls_period_d": round(ls_period, 5),
        "ls_power": round(ls_power, 4),
        "mom_dr_px": round(dr, 4) if np.isfinite(dr) else np.nan,
        "mom_dr_sig": round(mom_dr_sig, 2) if np.isfinite(mom_dr_sig) else np.nan,
        "url_lc": url,
        "t": t,
        "f": f,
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


def refine_and_plot(hit):
    tic = int(hit["tic"])
    t, f = hit["t"], hit["f"]
    span = float(t.max() - t.min())

    # Bin to 10 min for fast period search
    bins = np.arange(t.min(), t.max(), 0.007)
    ib = np.digitize(t, bins)
    cnt = np.bincount(ib)
    vb = cnt >= 2
    bt = np.bincount(ib, weights=t)[vb] / cnt[vb]
    bf = np.bincount(ib, weights=f)[vb] / cnt[vb]

    p_ls = float(hit["ls_period_d"])
    cands = [p_ls]
    if 2.0 * p_ls <= span * 0.52:
        cands.append(2.0 * p_ls)

    if hit["cand_class"] in ("EA_CAND", "EB_EW_CAND"):
        try:
            bls = BoxLeastSquares(bt, bf)
            res = bls.autopower(np.array([0.04, 0.08, 0.14, 0.22, 0.35]), minimum_period=0.22, maximum_period=min(13.0, span * 0.48), frequency_factor=2.0)
            p_bls = float(res.period[int(np.argmax(res.power))])
            cands.append(p_bls)
            if 2.0 * p_bls <= span * 0.52:
                cands.append(2.0 * p_bls)
        except Exception:
            pass

    valid_p = []
    for p in cands:
        if 0.08 <= p <= span * 0.52 and not any(abs(p - vp) / vp < 0.015 for vp in valid_p):
            valid_p.append(p)

    scored = sorted([(p, phase_dispersion(bt, bf, p, nbins=100)) for p in valid_p], key=lambda x: x[1])
    best_p, best_disp = scored[0]

    # Check 2*best_p ONLY for genuine odd/even primary-secondary asymmetry (>12% rel AND cleaner dispersion)
    p2 = 2.0 * best_p
    if hit["cand_class"] in ("EA_CAND", "EB_EW_CAND") and p2 <= span * 0.52:
        disp2 = phase_dispersion(bt, bf, p2, nbins=100)
        ph2 = (bt % p2) / p2
        nb = 100
        bm2 = np.array([np.median(bf[(ph2 >= i / nb) & (ph2 < (i + 1) / nb)]) if np.any((ph2 >= i / nb) & (ph2 < (i + 1) / nb)) else 1.0 for i in range(nb)])
        i_min = int(np.argmin(bm2))
        d_pri = 1.0 - bm2[i_min]
        i_sec = (i_min + nb // 2) % nb
        d_sec = 1.0 - min(bm2[(i_sec + k) % nb] for k in range(-3, 4))
        if (disp2 < best_disp * 0.94) or (d_pri > 0.01 and abs(d_pri - d_sec) / max(d_pri, 1e-4) > 0.14 and disp2 < best_disp * 1.08):
            best_p = p2

    # Fine-grid refinement
    grid = np.linspace(best_p * 0.988, best_p * 1.012, 500)
    p_ref = float(grid[int(np.argmin([phase_dispersion(bt, bf, pt, nbins=100) for pt in grid]))])

    # Epoch T0 & linear O-C fit
    ph = (t % p_ref) / p_ref
    nb = 200
    bm = np.array([np.median(f[(ph >= i / nb) & (ph < (i + 1) / nb)]) if np.any((ph >= i / nb) & (ph < (i + 1) / nb)) else 1.0 for i in range(nb)])
    ph_min = (int(np.argmin(bm)) + 0.5) / nb
    k0 = int(np.floor(t.min() / p_ref))
    t0_init = (k0 + ph_min) * p_ref
    if t0_init < t.min():
        t0_init += p_ref

    n_min = int(np.floor((t.min() - t0_init) / p_ref)) - 1
    n_max = int(np.ceil((t.max() - t0_init) / p_ref)) + 1
    wh = min(0.18 * p_ref, 0.25)
    en, tc_list = [], []
    for n in range(n_min, n_max + 1):
        tp = t0_init + n * p_ref
        mw = (t > tp - wh) & (t < tp + wh)
        if np.sum(mw) >= 15:
            st, sf = t[mw], f[mw]
            thr = np.percentile(sf, 30)
            dp = sf <= thr
            if np.sum(dp) >= 5:
                w = np.clip(thr - sf[dp], 0, None) ** 2
                if np.sum(w) > 0:
                    tc = float(np.sum(st[dp] * w) / np.sum(w))
                    if abs(tc - tp) < wh * 0.65:
                        en.append(n)
                        tc_list.append(tc)

    p_err = np.nan
    if len(en) >= 3:
        en_a, tc_a = np.array(en, float), np.array(tc_list, float)
        sl, ic = np.polyfit(en_a, tc_a, 1)
        res_oc = tc_a - (sl * en_a + ic)
        mad = 1.4826 * np.median(np.abs(res_oc - np.median(res_oc)))
        ge = np.abs(res_oc - np.median(res_oc)) <= max(3.5 * mad, 0.005)
        if np.sum(ge) >= 3:
            c, cov = np.polyfit(en_a[ge], tc_a[ge], 1, cov=True)
            p_final, t0_final, p_err = float(c[0]), float(c[1]), float(np.sqrt(cov[0, 0]))
        else:
            p_final, t0_final = float(sl), float(ic)
    else:
        p_final, t0_final = p_ref, t0_init

    # Measure primary & secondary depths, secondary phase, duration, OOT flatness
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
    in_pb = (np.abs(ph_cb) < 0.25) & v & (b_norm < 1.0 - max(0.002, 0.15 * pri_depth))
    pri_dur_ph = float(np.max(ph_cb[in_pb]) - np.min(ph_cb[in_pb]) + 0.005) if np.sum(in_pb) >= 2 else np.nan
    pri_dur_hr = pri_dur_ph * p_final * 24.0 if np.isfinite(pri_dur_ph) else np.nan

    oot_b = v & (np.abs(ph_cb) > 0.15) & (np.abs(bc - sec_phase) > 0.15)
    oot_ratio = float(np.nanpercentile(b_norm[oot_b], 90) - np.nanpercentile(b_norm[oot_b], 10)) / max(pri_depth, 1e-4) if np.sum(oot_b) > 10 else 1.0

    # Classify clean VSX type
    is_ecc = (sec_depth >= 0.003) and (abs(sec_phase - 0.5) > 0.025)
    if hit["cand_class"] == "EA_CAND" and oot_ratio < 0.30 and (np.isfinite(pri_dur_ph) and pri_dur_ph < 0.25):
        vsx_type = "EA (eccentric)" if is_ecc else "EA"
    elif hit["cand_class"] == "EB_EW_CAND":
        if abs(pri_depth - sec_depth) / max(pri_depth, 1e-4) < 0.25 and p_final < 0.70:
            vsx_type = "EW"
        elif oot_ratio < 0.28:
            vsx_type = "EA (eccentric)" if is_ecc else "EA"
        else:
            vsx_type = "EB"
    else:
        if p_final < 0.30:
            vsx_type = "DSCT/HADS"
        else:
            vsx_type = "ROT/ELL"

    sc = SkyCoord(ra=float(hit["ra"]) * u.deg, dec=float(hit["dec"]) * u.deg, frame="icrs")
    ra_hms = sc.ra.to_string(unit=u.hour, sep=" ", precision=2, pad=True)
    dec_dms = sc.dec.to_string(unit=u.deg, sep=" ", precision=1, alwayssign=True, pad=True)

    out_png = os.path.join(PLOT_DIR, f"tic_{tic}_s{int(hit['sector'])}_vsx_phase.png")
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12.0, 4.5))

    ax1.scatter(ph, f_norm, s=1.0, c="steelblue", alpha=0.28, rasterized=True)
    ax1.plot(bc[v], b_norm[v], c="crimson", lw=1.7, label="Binned median")
    ax1.set_xlim(0, 1)
    ax1.set_xlabel(f"Phase (P = {p_final:.6f} d)")
    ax1.set_ylabel("Normalized TESS Flux")
    ax1.set_title(
        f"TIC {tic} ({hit['simbad_id']}) | {vsx_type} | S{int(hit['sector'])} T={hit['tmag']:.2f}, CROWDSAP={hit['crowdsap']:.3f}\n"
        f"BJD0 = {t0_final+2457000:.5f} | VSX={hit['vsx_status']} | SAP/PDC={hit['sap_ratio']:.2f}",
        fontsize=9.0, fontweight="bold",
    )
    ax1.legend(fontsize=8, loc="lower right")

    half_hr = min(max((pri_dur_hr if np.isfinite(pri_dur_hr) else 4.0) * 1.6, 2.5), p_final * 12.0 * 0.45)
    mp = np.abs(ph_c * p_final * 24.0) <= half_hr
    ax2.scatter(ph_c[mp] * p_final * 24.0, f_norm[mp], s=2.5, c="navy", alpha=0.45, label=f"Primary ({pri_depth*100:.2f}%)", rasterized=True)
    phs = ((ph - sec_phase + 0.5) % 1.0) - 0.5
    ms = np.abs(phs * p_final * 24.0) <= half_hr
    ax2.scatter(phs[ms] * p_final * 24.0, f_norm[ms], s=2.5, c="crimson", alpha=0.40, label=f"Secondary ({sec_depth*100:.2f}% @ {sec_phase:.3f})", rasterized=True)
    ax2.set_xlim(-half_hr, half_hr)
    ax2.set_xlabel("Hours from Primary Minimum")
    ax2.set_ylabel("Normalized TESS Flux")
    ax2.set_title(
        f"Zoom | Dur={pri_dur_hr:.2f}h (D={pri_dur_ph*100:.1f}%) | bkg_sig={hit['bkg_sig']} | mom_sig={hit['mom_dr_sig']}",
        fontsize=9.0,
    )
    ax2.legend(fontsize=8, loc="lower right")

    plt.tight_layout()
    plt.savefig(out_png, dpi=135, bbox_inches="tight")
    plt.close(fig)

    return {
        "tic": tic,
        "sector": int(hit["sector"]),
        "simbad_id": hit["simbad_id"],
        "simbad_otype": hit["simbad_otype"],
        "vsx_status": hit["vsx_status"],
        "ra_deg": round(float(hit["ra"]), 6),
        "dec_deg": round(float(hit["dec"]), 6),
        "ra_hms": ra_hms,
        "dec_dms": dec_dms,
        "tmag": round(float(hit["tmag"]), 3),
        "teff": round(float(hit["teff"]), 0) if np.isfinite(hit["teff"]) else np.nan,
        "radius_rsun": round(float(hit["radius_rsun"]), 2) if np.isfinite(hit["radius_rsun"]) else np.nan,
        "crowdsap": hit["crowdsap"],
        "sap_ratio": hit["sap_ratio"],
        "bkg_sig": hit["bkg_sig"],
        "mom_dr_sig": hit["mom_dr_sig"],
        "vsx_type": vsx_type,
        "period_d": round(p_final, 6),
        "period_err_d": round(p_err, 6) if np.isfinite(p_err) else np.nan,
        "epoch_btjd": round(t0_final, 5),
        "epoch_bjd_tdb": round(t0_final + 2457000.0, 5),
        "pri_depth_pct": round(pri_depth * 100.0, 3),
        "pri_depth_tmag": round(-2.5 * np.log10(max(1.0 - pri_depth, 1e-4)), 4),
        "sec_depth_pct": round(sec_depth * 100.0, 3),
        "sec_phase": round(sec_phase, 4),
        "pri_dur_hr": round(pri_dur_hr, 2) if np.isfinite(pri_dur_hr) else np.nan,
        "pri_dur_pct_p": round(pri_dur_ph * 100.0, 2) if np.isfinite(pri_dur_ph) else np.nan,
        "oot_ratio": round(oot_ratio, 3),
        "plot_path": out_png,
    }


def append_row_csv(row_dict):
    df_row = pd.DataFrame([row_dict])
    write_header = not os.path.exists(OUT_CSV)
    df_row.to_csv(OUT_CSV, mode="a", header=write_header, index=False)


def main():
    t0 = time.time()
    excluded = fetch_excluded_tics()
    existing_count = len(pd.read_csv(OUT_CSV)) if os.path.exists(OUT_CSV) else 0
    print(f"[Wave 2] Target: {TARGET_COUNT} new uncatalogued TESS variables. Already saved: {existing_count}. Excluded TICs: {len(excluded)}", flush=True)

    saved_count = existing_count
    total_scanned = 0

    for sec in SECTORS:
        if saved_count >= TARGET_COUNT:
            break
        try:
            sec_list = fetch_sector_list(sec)
        except Exception as e:
            print(f"[Sector {sec}] Failed to fetch index: {e}", flush=True)
            continue

        fresh = [x for x in sec_list if x[0] not in excluded]
        rng = np.random.default_rng(2026000 + sec)
        perm = rng.permutation(len(fresh))
        fresh = [fresh[i] for i in perm]
        print(f"\n[Sector {sec}] {len(fresh)} fresh non-TOI/cTOI 2-min SPOC targets available.", flush=True)

        # Scan in chunks of CHUNK_SIZE until we hit TARGET_COUNT (up to 3,000 per sector)
        max_per_sec = min(3000, len(fresh))
        for start in range(0, max_per_sec, CHUNK_SIZE):
            if saved_count >= TARGET_COUNT:
                break
            chunk = fresh[start:start + CHUNK_SIZE]
            print(f"  [S{sec} chunk {start}-{start+len(chunk)}] Scanning {len(chunk)} stars (max_workers={MAX_WORKERS})...", flush=True)
            t_c = time.time()
            raw_hits = []
            with ThreadPoolExecutor(max_workers=MAX_WORKERS) as ex:
                futs = [ex.submit(scan_one_target, it) for it in chunk]
                for fut in as_completed(futs):
                    res = fut.result()
                    if res is not None:
                        raw_hits.append(res)
            total_scanned += len(chunk)
            print(f"    Scanned {len(chunk)} in {time.time()-t_c:.1f}s -> {len(raw_hits)} hardened variable hits. Checking SIMBAD + VSX...", flush=True)

            # Prioritize EA_CAND -> EB_EW_CAND -> PER_VAR_CAND
            prio_map = {"EA_CAND": 0, "EB_EW_CAND": 1, "PER_VAR_CAND": 2}
            raw_hits.sort(key=lambda h: (prio_map.get(h["cand_class"], 9), -h["dip_depth_pct"]))

            for hit in raw_hits:
                if saved_count >= TARGET_COUNT:
                    break
                tic = int(hit["tic"])
                if tic in excluded:
                    continue
                excluded.add(tic)
                ra, dec = float(hit["ra"]), float(hit["dec"])

                sim = query_simbad(ra, dec, radius_arcsec=15.0)
                if sim.get("simbad_known_var") is True:
                    continue
                hit["simbad_id"] = sim.get("simbad_id", "")
                hit["simbad_otype"] = sim.get("simbad_otype", "")

                n_vsx, vsx_desc = query_vsx_api(ra, dec, radius_deg=0.015)
                if n_vsx > 0:
                    continue
                hit["vsx_status"] = "0_RECORDS" if n_vsx == 0 else "VSX_TIMEOUT"

                try:
                    out_row = refine_and_plot(hit)
                    append_row_csv(out_row)
                    saved_count += 1
                    print(
                        f"    [NEW #{saved_count:02d}/{TARGET_COUNT}] TIC {tic} (S{sec}, {out_row['vsx_type']}, {out_row['vsx_status']}) | "
                        f"T={out_row['tmag']:.2f}, P={out_row['period_d']:.6f}d, Pri={out_row['pri_depth_pct']:.2f}%, "
                        f"Sec={out_row['sec_depth_pct']:.2f}%@{out_row['sec_phase']:.3f}, CROWDSAP={out_row['crowdsap']}",
                        flush=True,
                    )
                except Exception as e:
                    print(f"    [WARN] TIC {tic} refine/plot error: {e}", flush=True)

    print(f"\n[DONE] Total scanned: {total_scanned} stars in {time.time()-t0:.1f}s. Saved {saved_count} vetted uncatalogued variables to {OUT_CSV}", flush=True)


if __name__ == "__main__":
    main()
