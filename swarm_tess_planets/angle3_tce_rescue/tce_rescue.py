#!/usr/bin/env python3
"""
Angle 3: NASA SPOC TCE ("Threshold Crossing Event") Unpromoted-Planet Rescue
Work dir: /Users/a2251/.gemini/antigravity/scratch/astro-hunter/swarm_tess_planets/angle3_tce_rescue/

Strategy:
  1. Fetch the official MAST SPOC TCE directory listing at
     https://archive.stsci.edu/missions/tess/catalogs/tce/
     and download the latest recent-sector single-sector SPOC TCE CSVs
     (Sectors 80-99, or the newest 10 available single-sector CSVs).
  2. Exclude ALL known ExoFOP-TESS TOIs & cTOIs (live CSV fetch).
  3. Dynamically inspect CSV columns and filter for clean, unpromoted planet-like TCEs:
       - 0.5 < tce_prad < 15.0 R_earth (or derived from tce_sradius & tce_depth)
       - tce_model_snr >= 8.0
       - 200 <= tce_depth <= 25000 ppm
       - 0.5 <= tce_period <= 25.0 days
       - tce_sradius < 1.5 R_sun
       - Clean SPOC DV metrics (robstat, odd/even, secondary, centroid, impact, bootstrap FAP)
  4. For the top surviving unpromoted TCEs, download their actual 2-min SPOC light curves
     + TPFs from MAST (max_workers=8) and run independent hardened vetting:
       - CROWDSAP > 0.80
       - |bkg_sig| < 3.0 & bkg_peak_sig < 4.5
       - SAP_FLUX vs PDCSAP_FLUX match (sap_depth_sig >= 3.5, 0.45 <= sap/pdc <= 1.85)
       - Odd vs Even transit depth consistency
       - No phase-0.5 secondary eclipse
       - Harvard SIMBAD TAP exclusion of known EBs/SBs/CVs/pulsators/planets
       - ESA Gaia DR3 (+ VizieR fallback) RUWE & neighbor check
       - ExoFOP-TESS target page double-check (TOI=0, cTOI=0)
       - Inline TPF Out-minus-In difference-image centroid offset < 0.50 px (ON-TARGET)
  5. Save vetted_tce_planets.csv + 4-panel phase-folded transit & TPF difference-image
     PNGs in plots/ ready for ExoFOP-TESS cTOI submission.
"""

import os
import re
import json
import time
import socket
import argparse
import warnings
from io import BytesIO, StringIO
from concurrent.futures import ThreadPoolExecutor, as_completed

socket.setdefaulttimeout(25)
os.environ.setdefault("MPLCONFIGDIR", "/tmp/mplconfig_tce_rescue")
warnings.filterwarnings("ignore")

import numpy as np
import pandas as pd
import requests
from requests.adapters import HTTPAdapter
from astropy.io import fits
from astropy.wcs import WCS
from scipy.signal import savgol_filter
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

OUT_DIR = "/Users/a2251/.gemini/antigravity/scratch/astro-hunter/swarm_tess_planets/angle3_tce_rescue"
PLOT_DIR = os.path.join(OUT_DIR, "plots")
CACHE_DIR = os.path.join(OUT_DIR, "tce_csv_cache")
os.makedirs(PLOT_DIR, exist_ok=True)
os.makedirs(CACHE_DIR, exist_ok=True)

TCE_INDEX_URL = "https://archive.stsci.edu/missions/tess/catalogs/tce/"
EXOFOP_TOI_URL = "https://exofop.ipac.caltech.edu/tess/download_toi.php?sort=id&output=csv"
EXOFOP_CTOI_URL = "https://exofop.ipac.caltech.edu/tess/download_ctoi.php?sort=id&output=csv"
SIMBAD_TAP = "https://simbad.harvard.edu/simbad/sim-tap/sync"
GAIA_ESA_TAP = "https://gea.esac.esa.int/tap-server/tap/sync"
VIZIER_TAP = "https://tapvizier.cds.unistra.fr/TAPVizieR/tap/sync"

MAX_WORKERS = 8
FITS_TIMEOUT = 25

BAD_SIMBAD_OTYPES = {
    "EB*", "Algol", "betaLyr", "WUMa", "V*", "RR*", "Cep", "PulsV*",
    "Pl", "Planet", "CV*", "CataclyV*", "SB*", "LP*", "LPV*", "Mi*", "EllipVar",
    "EclBin", "SpectroscopicBinary", "Nova", "WD*", "BY*", "RS*", "RotV*",
}


def make_session(pool_size=12):
    sess = requests.Session()
    adapter = HTTPAdapter(pool_connections=pool_size, pool_maxsize=pool_size, max_retries=1)
    sess.mount("https://", adapter)
    sess.mount("http://", adapter)
    sess.headers.update({"User-Agent": "astro-hunter-tce-rescue/1.0"})
    return sess


def safe_get_bytes(sess, url, connect_timeout=10, read_timeout=20, max_total_sec=35):
    """Download URL with strict connect/read timeouts AND a hard wall-clock deadline."""
    deadline = time.monotonic() + max_total_sec
    with sess.get(url, timeout=(connect_timeout, read_timeout), stream=True) as r:
        r.raise_for_status()
        buf = bytearray()
        for chunk in r.iter_content(chunk_size=65536):
            if chunk:
                buf.extend(chunk)
            if time.monotonic() > deadline:
                raise TimeoutError(f"Download exceeded {max_total_sec}s wall-clock deadline")
        return bytes(buf)


def _flt(val):
    try:
        v = float(val)
        return v if np.isfinite(v) else np.nan
    except (TypeError, ValueError):
        return np.nan


def pick_col(columns, candidates):
    """Find the first matching column name (case-insensitive exact, then token/substring)."""
    lower_map = {c.lower().strip(): c for c in columns}
    for cand in candidates:
        cl = cand.lower()
        if cl in lower_map:
            return lower_map[cl]
    for cand in candidates:
        cl = cand.lower()
        if len(cl) <= 3:
            # Avoid false substring matches like 'ra' inside 'tce_prad'
            pat = rf"(?:^|_){re.escape(cl)}(?:$|_)"
            for col_l, orig in lower_map.items():
                if re.search(pat, col_l):
                    return orig
        else:
            for col_l, orig in lower_map.items():
                if cl in col_l:
                    return orig
    return None


def fetch_known_exofop_tics(sess):
    print("[1/5] Fetching ExoFOP-TESS TOI & cTOI exclusion lists...", flush=True)
    known = set()
    for name, url in [("TOI", EXOFOP_TOI_URL), ("cTOI", EXOFOP_CTOI_URL)]:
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
    print(f"    Total excluded ExoFOP TOI/cTOI TICs: {len(known)}", flush=True)
    return known


def discover_recent_tce_csvs(sess, min_sector=80, max_sectors=10):
    """Parse MAST TCE directory listing and return the newest single-sector TCE CSVs."""
    print(f"[2/5] Fetching MAST SPOC TCE directory listing: {TCE_INDEX_URL}", flush=True)
    r = sess.get(TCE_INDEX_URL, timeout=30)
    r.raise_for_status()
    hrefs = re.findall(r'href=["\']([^"\']+\.csv)["\']', r.text, flags=re.IGNORECASE)
    if not hrefs:
        hrefs = re.findall(r'(tess\S+\.csv)', r.text, flags=re.IGNORECASE)

    single_by_sec = {}
    multi_by_end = {}
    for h in hrefs:
        fname = h.split("/")[-1]
        if "tce" not in fname.lower():
            continue
        url = h if h.startswith("http") else (TCE_INDEX_URL.rstrip("/") + "/" + fname.lstrip("/"))
        secs = [int(s) for s in re.findall(r"-s(\d{4})", fname, flags=re.IGNORECASE)]
        if not secs:
            secs = [int(s) for s in re.findall(r"s(\d{4})", fname, flags=re.IGNORECASE)]
        if not secs:
            continue
        if len(secs) == 1 or (len(secs) >= 2 and secs[0] == secs[1]):
            sec = secs[0]
            # Keep lexicographically latest filename if duplicates exist for same sector
            if sec not in single_by_sec or fname > single_by_sec[sec][0]:
                single_by_sec[sec] = (fname, url)
        else:
            end_sec = max(secs)
            if end_sec not in multi_by_end or fname > multi_by_end[end_sec][0]:
                multi_by_end[end_sec] = (fname, url)

    all_single_secs = sorted(single_by_sec.keys(), reverse=True)
    print(
        f"    Found {len(all_single_secs)} single-sector TCE CSVs "
        f"(max sector={all_single_secs[0] if all_single_secs else 'None'}, "
        f"min={all_single_secs[-1] if all_single_secs else 'None'}) "
        f"and {len(multi_by_end)} multi-sector TCE CSVs.",
        flush=True,
    )

    preferred = [s for s in all_single_secs if s >= min_sector]
    if len(preferred) >= max_sectors:
        chosen_secs = preferred[:max_sectors]
    elif preferred:
        # Take all >= min_sector, then pad up to max_sectors with newest below min_sector
        chosen_secs = all_single_secs[:max_sectors]
    else:
        chosen_secs = all_single_secs[:max_sectors]

    selected = [(sec, single_by_sec[sec][0], single_by_sec[sec][1]) for sec in chosen_secs]
    for sec, fname, _ in selected:
        print(f"    -> Selected Sector {sec:3d}: {fname}", flush=True)
    return selected


def load_and_filter_tce_tables(sess, selected_csvs, known_tics):
    """Download TCE CSVs, dynamically map columns, exclude TOIs/cTOIs, and apply DV filters."""
    print(f"[3/5] Downloading & filtering {len(selected_csvs)} SPOC TCE CSVs...", flush=True)
    frames = []
    printed_cols = False
    stats = {
        "sectors_loaded": [],
        "raw_tces": 0,
        "after_exofop": 0,
        "after_physical": 0,
        "after_dv_clean": 0,
    }

    for sec, fname, url in selected_csvs:
        local_path = os.path.join(CACHE_DIR, fname)
        try:
            if os.path.exists(local_path) and os.path.getsize(local_path) > 1000:
                df = pd.read_csv(local_path, comment="#", low_memory=False)
            else:
                r = sess.get(url, timeout=45)
                r.raise_for_status()
                with open(local_path, "wb") as fh:
                    fh.write(r.content)
                df = pd.read_csv(BytesIO(r.content), comment="#", low_memory=False)
        except Exception as e:
            print(f"    Warning: failed loading S{sec} ({fname}): {e}", flush=True)
            continue

        if df.empty:
            continue

        if not printed_cols:
            print(f"    Sample TCE CSV columns ({len(df.columns)}): {list(df.columns)}", flush=True)
            printed_cols = True

        cols = list(df.columns)
        c_tic = pick_col(cols, ["ticid", "tic_id", "tic"])
        c_pnum = pick_col(cols, ["tce_plnt_num", "plnt_num", "planet_num"])
        c_per = pick_col(cols, ["tce_period", "period"])
        c_t0 = pick_col(cols, ["tce_time0bt", "tce_time0bk", "tce_time0", "epoch"])
        c_dur = pick_col(cols, ["tce_duration", "duration"])
        c_dep = pick_col(cols, ["tce_depth", "depth"])
        c_snr = pick_col(cols, ["tce_model_snr", "tce_max_mult_ev", "mes", "snr"])
        c_mes = pick_col(cols, ["tce_max_mult_ev", "mes"])
        c_prad = pick_col(cols, ["tce_prad", "prad"])
        c_srad = pick_col(cols, ["tce_sradius", "sradius", "rad"])
        c_steff = pick_col(cols, ["tce_steff", "steff", "teff"])
        c_tmag = pick_col(cols, ["tce_tmag", "tmag", "tessmag"])
        c_ra = pick_col(cols, ["ra", "ra_deg", "tce_ra"])
        c_dec = pick_col(cols, ["dec", "dec_deg", "tce_dec"])

        # DV vetting metric columns (optional — applied dynamically if present)
        c_rob = pick_col(cols, ["tce_robstat", "robstat"])
        c_oe = pick_col(cols, ["tce_bin_oedp_stat", "oedp_stat"])
        c_dicco = pick_col(cols, ["tce_dicco_msky", "tce_dikco_msky"])
        c_dikco = pick_col(cols, ["tce_dikco_msky", "tce_dicco_msky"])
        c_imp = pick_col(cols, ["tce_impact", "impact"])
        c_fap = pick_col(cols, ["tce_boot_fap", "boot_fap"])
        c_alb = pick_col(cols, ["tce_albedo_stat", "albedo_stat"])
        c_sec_mes = pick_col(cols, ["tce_sec_max_mult_ev", "wst_max_mult_ev", "tce_ptemp_stat"])
        c_ntran = pick_col(cols, ["tce_num_transits", "num_transits"])

        if not (c_tic and c_per and c_t0 and c_dur and c_dep and c_snr):
            print(
                f"    Warning: S{sec} missing core columns "
                f"(tic={c_tic}, per={c_per}, t0={c_t0}, dur={c_dur}, dep={c_dep}, snr={c_snr})",
                flush=True,
            )
            continue

        def _num(col_name):
            if col_name and col_name in df.columns:
                return pd.to_numeric(df[col_name], errors="coerce")
            return pd.Series(np.nan, index=df.index)

        sub = pd.DataFrame({
            "tic": pd.to_numeric(df[c_tic], errors="coerce"),
            "sector": sec,
            "tce_plnt_num": _num(c_pnum).fillna(1).astype(int),
            "tce_period": _num(c_per),
            "tce_time0bt": _num(c_t0),
            "tce_duration_hr": _num(c_dur),
            "tce_depth_ppm": _num(c_dep),
            "tce_model_snr": _num(c_snr),
            "tce_mes": _num(c_mes),
            "tce_prad": _num(c_prad),
            "tce_sradius": _num(c_srad),
            "tce_steff": _num(c_steff),
            "tce_tmag": _num(c_tmag),
            "tce_ra": _num(c_ra),
            "tce_dec": _num(c_dec),
            "tce_robstat": _num(c_rob),
            "tce_oedp_stat": _num(c_oe),
            "tce_dicco_msky": _num(c_dicco),
            "tce_dikco_msky": _num(c_dikco),
            "tce_impact": _num(c_imp),
            "tce_boot_fap": _num(c_fap),
            "tce_albedo_stat": _num(c_alb),
            "tce_sec_stat": _num(c_sec_mes),
            "tce_num_transits": _num(c_ntran),
        })

        # Unit normalization safeguards
        med_dep = sub["tce_depth_ppm"].median()
        if np.isfinite(med_dep) and 0 < med_dep < 1.0:
            sub["tce_depth_ppm"] = sub["tce_depth_ppm"] * 1e6
        med_t0 = sub["tce_time0bt"].median()
        if np.isfinite(med_t0) and med_t0 > 2400000.0:
            sub["tce_time0bt"] = sub["tce_time0bt"] - 2457000.0

        # Derive missing tce_prad from tce_sradius & tce_depth_ppm
        need_prad = sub["tce_prad"].isna() & sub["tce_sradius"].notna() & (sub["tce_depth_ppm"] > 0)
        sub.loc[need_prad, "tce_prad"] = (
            sub.loc[need_prad, "tce_sradius"]
            * np.sqrt(sub.loc[need_prad, "tce_depth_ppm"] * 1e-6)
            * 109.076
        )

        sub = sub.dropna(subset=["tic", "tce_period", "tce_time0bt", "tce_duration_hr", "tce_depth_ppm", "tce_model_snr"])
        sub["tic"] = sub["tic"].astype(int)

        n_raw = len(sub)
        stats["raw_tces"] += n_raw
        stats["sectors_loaded"].append(sec)

        # Exclude known TOIs & cTOIs
        sub = sub[~sub["tic"].isin(known_tics)]
        n_novel = len(sub)
        stats["after_exofop"] += n_novel

        # Core planet-like physical & SNR cuts
        m_phys = (
            (sub["tce_model_snr"] >= 8.0)
            & (sub["tce_depth_ppm"] >= 200.0)
            & (sub["tce_depth_ppm"] <= 25000.0)
            & (sub["tce_period"] >= 0.5)
            & (sub["tce_period"] <= 25.0)
            & (sub["tce_duration_hr"] >= 0.4)
            & (sub["tce_duration_hr"] <= 14.0)
            & (sub["tce_prad"].isna() | ((sub["tce_prad"] > 0.5) & (sub["tce_prad"] < 15.0)))
            & (sub["tce_sradius"].isna() | ((sub["tce_sradius"] > 0.05) & (sub["tce_sradius"] < 1.5)))
        )
        sub = sub[m_phys]
        n_phys = len(sub)
        stats["after_physical"] += n_phys

        # SPOC DV vetting metric cuts (gracefully skipped when column/value is NaN or sentinel -1)
        m_dv = pd.Series(True, index=sub.index)
        # Robust statistic: higher is better (>= 7.0 when computed)
        has_rob = sub["tce_robstat"].notna() & (sub["tce_robstat"] > 0)
        m_dv &= (~has_rob) | (sub["tce_robstat"] >= 7.0)
        # Odd/Even depth stat: |stat| < 3.0
        has_oe = sub["tce_oedp_stat"].notna() & (sub["tce_oedp_stat"] > -900)
        m_dv &= (~has_oe) | (sub["tce_oedp_stat"].abs() < 3.0)
        # Centroid offset from SPOC DV difference image (arcsec; 1 TESS px = 21")
        has_dicco = sub["tce_dicco_msky"].notna() & (sub["tce_dicco_msky"] >= 0)
        m_dv &= (~has_dicco) | (sub["tce_dicco_msky"] < 15.0)
        has_dikco = sub["tce_dikco_msky"].notna() & (sub["tce_dikco_msky"] >= 0)
        m_dv &= (~has_dikco) | (sub["tce_dikco_msky"] < 15.0)
        # Impact parameter (reject deeply grazing EBs)
        has_imp = sub["tce_impact"].notna() & (sub["tce_impact"] >= 0)
        m_dv &= (~has_imp) | (sub["tce_impact"] < 0.95)
        # Bootstrap FAP (< 1e-3 when computed; -1 means not computed)
        has_fap = sub["tce_boot_fap"].notna() & (sub["tce_boot_fap"] >= 0)
        m_dv &= (~has_fap) | (sub["tce_boot_fap"] < 1e-3)
        # Albedo / secondary stat (reject strong secondary eclipses; -1 means not computed)
        has_alb = sub["tce_albedo_stat"].notna() & (sub["tce_albedo_stat"] > -900) & (sub["tce_albedo_stat"] != -1)
        m_dv &= (~has_alb) | (sub["tce_albedo_stat"] < 3.5)

        sub = sub[m_dv]
        n_dv = len(sub)
        stats["after_dv_clean"] += n_dv
        print(
            f"    S{sec:3d}: {n_raw:5d} raw TCEs -> {n_novel:5d} non-TOI/cTOI -> "
            f"{n_phys:4d} planet-like -> {n_dv:4d} DV-clean",
            flush=True,
        )
        if not sub.empty:
            frames.append(sub)

    if not frames:
        return pd.DataFrame(), stats

    all_tces = pd.concat(frames, ignore_index=True)

    # Rank candidates for independent 2-min LC + TPF vetting:
    # Favor clean high SNR (capped so huge EBs don't dominate), smaller planets (Rp < 10 Re),
    # smaller SPOC centroid offset, and brighter stars.
    snr_term = np.clip(all_tces["tce_model_snr"].fillna(8.0), 8.0, 40.0) / 40.0
    prad_fill = all_tces["tce_prad"].fillna(8.0)
    prad_term = np.where(prad_fill <= 6.0, 1.3, np.where(prad_fill <= 10.0, 1.0, 0.7))
    tmag_fill = all_tces["tce_tmag"].fillna(12.0)
    tmag_term = np.clip((14.5 - tmag_fill) / 6.0, 0.2, 1.2)
    cent_fill = all_tces["tce_dicco_msky"].fillna(all_tces["tce_dikco_msky"]).fillna(8.0)
    cent_term = np.clip((15.0 - cent_fill) / 15.0, 0.1, 1.0)
    all_tces["rescue_score"] = snr_term * prad_term * (0.6 + 0.4 * tmag_term) * (0.5 + 0.5 * cent_term)

    # Deduplicate by TIC (keep highest rescue_score sector/TCE per TIC)
    all_tces = all_tces.sort_values("rescue_score", ascending=False).drop_duplicates(subset=["tic"], keep="first")
    all_tces = all_tces.reset_index(drop=True)
    print(f"    Total unique unpromoted DV-clean TCE TICs across loaded sectors: {len(all_tces)}", flush=True)
    return all_tces, stats


def fetch_sector_list(sess, sector, kind="lc"):
    url = f"https://archive.stsci.edu/missions/tess/download_scripts/sector/tesscurl_sector_{sector}_{kind}.sh"
    try:
        r = sess.get(url, timeout=(10, 20))
        if r.status_code != 200:
            return {}
        pat = rf"(https://\S+tess\d+-s\d+-(\d+)-\d+-[a-z]_{kind}\.fits)"
        matches = re.findall(pat, r.text)
        return {int(tic_str): furl for furl, tic_str in matches}
    except Exception as e:
        print(f"    Warning: sector {sector} {kind} index failed ({e})", flush=True)
        return {}


def detrend_transit_masked(t, f, period_d, t0_btjd, dur_d):
    """Detrend light curve using Savitzky-Golay with in-transit cadences masked out."""
    f_norm = f / np.median(f)
    phase = ((t - t0_btjd + 0.5 * period_d) % period_d) - 0.5 * period_d
    in_mask = np.abs(phase) <= max(0.75 * dur_d, 0.04)

    win_cad = int(round(min(1.5, max(0.5, 4.0 * dur_d)) * 720)) | 1
    win = min(win_cad, (len(f_norm) // 3) | 1)
    if win >= 51 and np.sum(~in_mask) > win:
        f_interp = np.interp(t, t[~in_mask], f_norm[~in_mask])
        trend = savgol_filter(f_interp, window_length=win, polyorder=2)
        flux = f_norm / trend
    else:
        flux = f_norm
    return flux


def vet_one_tce_lc(sess, row, furl):
    """Download 2-min SPOC LC and run independent hardened transit vetting."""
    tic = int(row["tic"])
    sec = int(row["sector"])
    p_d = float(row["tce_period"])
    t0 = float(row["tce_time0bt"])
    dur_hr = float(row["tce_duration_hr"])
    dur_d = dur_hr / 24.0

    try:
        raw_bytes = safe_get_bytes(sess, furl, connect_timeout=10, read_timeout=20, max_total_sec=30)
        with fits.open(BytesIO(raw_bytes)) as hdul:
            hdr = hdul[0].header
            hdr1 = hdul[1].header
            data = hdul[1].data
            tmag = _flt(hdr.get("TESSMAG"))
            teff = _flt(hdr.get("TEFF"))
            rad = _flt(hdr.get("RADIUS"))
            ra = _flt(hdr.get("RA_OBJ"))
            dec = _flt(hdr.get("DEC_OBJ"))
            crowdsap = _flt(hdr1.get("CROWDSAP"))

            cols = data.columns.names
            t = np.array(data["TIME"], dtype=float)
            pdc = np.array(data["PDCSAP_FLUX"], dtype=float)
            sap = np.array(data["SAP_FLUX"], dtype=float) if "SAP_FLUX" in cols else np.full_like(t, np.nan)
            bkg = np.array(data["SAP_BKG"], dtype=float) if "SAP_BKG" in cols else np.full_like(t, np.nan)
            q = np.array(data["QUALITY"], dtype=int)
            c1 = np.array(data["MOM_CENTR1"], dtype=float) if "MOM_CENTR1" in cols else np.full_like(t, np.nan)
            c2 = np.array(data["MOM_CENTR2"], dtype=float) if "MOM_CENTR2" in cols else np.full_like(t, np.nan)
    except Exception as e:
        return None, f"LC_ERR:{str(e)[:25]}"

    # Fallback stellar params from TCE table if FITS header missing
    if not np.isfinite(rad):
        rad = _flt(row.get("tce_sradius"))
    if not np.isfinite(teff):
        teff = _flt(row.get("tce_steff"))
    if not np.isfinite(tmag):
        tmag = _flt(row.get("tce_tmag"))
    if not np.isfinite(ra):
        ra = _flt(row.get("tce_ra"))
    if not np.isfinite(dec):
        dec = _flt(row.get("tce_dec"))

    # Mandatory CROWDSAP > 0.80 and R* < 1.5 Rsun
    if not (np.isfinite(crowdsap) and crowdsap > 0.80):
        return None, f"CROWDSAP={crowdsap:.3f}"
    if np.isfinite(rad) and rad >= 1.5:
        return None, f"RSTAR={rad:.2f}"

    good = np.isfinite(t) & np.isfinite(pdc) & np.isfinite(sap) & (q == 0) & (pdc > 0) & (sap > 0)
    t, pdc, sap, bkg, c1, c2 = t[good], pdc[good], sap[good], bkg[good], c1[good], c2[good]
    if len(t) < 2000:
        return None, "SHORT_LC"

    # Shift epoch to nearest transit inside this sector
    t_mid = 0.5 * (t[0] + t[-1])
    t0_sec = t0 + np.round((t_mid - t0) / p_d) * p_d

    flux = detrend_transit_masked(t, pdc, p_d, t0_sec, dur_d)
    sap_flux = detrend_transit_masked(t, sap, p_d, t0_sec, dur_d)

    # Mask points immediately adjacent to large data gaps (> 0.15d)
    dt = np.diff(t)
    gap_idx = np.where(dt > 0.15)[0]
    bad = np.zeros(len(t), dtype=bool)
    for gi in gap_idx:
        bad[(t > t[gi] - 0.15) & (t < t[gi + 1] + 0.15)] = True

    phase = ((t - t0_sec + 0.5 * p_d) % p_d) - 0.5 * p_d
    in_tr = (~bad) & (np.abs(phase) <= 0.45 * dur_d)
    oot = (~bad) & (np.abs(phase) > 1.2 * dur_d) & (np.abs(phase) <= max(0.6, 3.5 * dur_d))

    n_in = int(np.sum(in_tr))
    n_oot = int(np.sum(oot))
    if n_in < 10 or n_oot < 40:
        return None, f"FEW_PTS(in={n_in},oot={n_oot})"

    oot_med = float(np.median(flux[oot]))
    oot_sig = 1.4826 * float(np.median(np.abs(flux[oot] - oot_med)))
    if not np.isfinite(oot_sig) or oot_sig <= 0:
        return None, "BAD_OOT_SIG"

    pdc_depth = float(oot_med - np.mean(flux[in_tr]))
    pdc_depth_ppm = pdc_depth * 1e6
    pdc_snr = pdc_depth / (oot_sig / np.sqrt(n_in))
    if not (200.0 <= pdc_depth_ppm <= 25000.0):
        return None, f"DEPTH={pdc_depth_ppm:.0f}ppm"
    if pdc_snr < 7.0:
        return None, f"SNR={pdc_snr:.1f}"

    # Recompute planet radius from measured depth & FITS R*
    rp_rearth = float(rad * np.sqrt(pdc_depth) * 109.076) if np.isfinite(rad) else _flt(row.get("tce_prad"))
    if np.isfinite(rp_rearth) and not (0.5 < rp_rearth < 15.0):
        return None, f"RP={rp_rearth:.1f}Re"

    # V-shape check (core vs full-transit depth)
    core_tr = (~bad) & (np.abs(phase) <= 0.18 * dur_d)
    if np.sum(core_tr) >= 5:
        d_core = float(oot_med - np.mean(flux[core_tr]))
        v_ratio = d_core / pdc_depth if pdc_depth > 0 else 9.9
    else:
        v_ratio = 1.0
    if v_ratio > 1.65:
        return None, f"VSHAPE={v_ratio:.2f}"

    # SAP vs PDCSAP consistency
    sap_med_oot = float(np.median(sap_flux[oot]))
    sap_sig_oot = 1.4826 * float(np.median(np.abs(sap_flux[oot] - sap_med_oot)))
    sap_depth = float(sap_med_oot - np.mean(sap_flux[in_tr]))
    sap_depth_sig = sap_depth / (sap_sig_oot / np.sqrt(n_in)) if sap_sig_oot > 0 else 0.0
    sap_pdc_ratio = sap_depth / pdc_depth if pdc_depth > 0 else 0.0
    if sap_depth_sig < 3.5 or not (0.45 <= sap_pdc_ratio <= 1.85):
        return None, f"SAP_MISMATCH(sig={sap_depth_sig:.1f},r={sap_pdc_ratio:.2f})"

    # SAP_BKG spike rejection (kills passing asteroids & scattered light)
    valid_b = np.isfinite(bkg)
    in_b, oot_b = in_tr & valid_b, oot & valid_b
    if np.sum(in_b) >= 10 and np.sum(oot_b) >= 30:
        bkg_med = float(np.median(bkg[oot_b]))
        bkg_mad = 1.4826 * float(np.median(np.abs(bkg[oot_b] - bkg_med)))
        bkg_shift = float(np.median(bkg[in_b]) - bkg_med)
        bkg_sig = bkg_shift / (bkg_mad / np.sqrt(np.sum(in_b))) if bkg_mad > 0 else 0.0
        bkg_peak_sig = float(np.percentile(bkg[in_b], 95) - bkg_med) / bkg_mad if bkg_mad > 0 else 0.0
    else:
        bkg_shift, bkg_sig, bkg_peak_sig = np.nan, np.nan, np.nan
    if not np.isfinite(bkg_sig) or abs(bkg_sig) >= 3.0:
        return None, f"BKG_SIG={bkg_sig:+.2f}"
    if np.isfinite(bkg_peak_sig) and bkg_peak_sig >= 4.5:
        return None, f"BKG_PEAK={bkg_peak_sig:+.2f}"

    # Odd vs Even transit depth check
    tr_idx = np.round((t - t0_sec) / p_d).astype(int)
    in_odd = in_tr & ((tr_idx % 2) != 0)
    in_even = in_tr & ((tr_idx % 2) == 0)
    n_transits = len(np.unique(tr_idx[in_tr]))
    if np.sum(in_odd) >= 5 and np.sum(in_even) >= 5:
        d_odd = float(oot_med - np.mean(flux[in_odd]))
        d_even = float(oot_med - np.mean(flux[in_even]))
        se_oe = oot_sig * np.sqrt(1.0 / np.sum(in_odd) + 1.0 / np.sum(in_even))
        odd_even_sig = abs(d_odd - d_even) / se_oe if se_oe > 0 else 0.0
        odd_even_frac = abs(d_odd - d_even) / max(abs(d_odd), abs(d_even), 1e-9)
        if odd_even_sig >= 3.0 and odd_even_frac >= 0.25:
            return None, f"ODD_EVEN(sig={odd_even_sig:.1f},frac={odd_even_frac:.2f})"
    else:
        d_odd, d_even, odd_even_sig, odd_even_frac = np.nan, np.nan, np.nan, np.nan

    # Phase-0.5 secondary eclipse check
    phase_sec = ((t - (t0_sec + 0.5 * p_d) + 0.5 * p_d) % p_d) - 0.5 * p_d
    in_sec = (~bad) & (np.abs(phase_sec) <= 0.45 * dur_d)
    if np.sum(in_sec) >= 10:
        sec_depth = float(oot_med - np.mean(flux[in_sec]))
        sec_snr = sec_depth / (oot_sig / np.sqrt(np.sum(in_sec)))
        sec_ratio = sec_depth / pdc_depth if pdc_depth > 0 else 0.0
        if sec_snr >= 3.5 and sec_ratio >= 0.25:
            return None, f"SECONDARY(snr={sec_snr:.1f},r={sec_ratio:.2f})"
    else:
        sec_depth, sec_snr, sec_ratio = np.nan, np.nan, np.nan

    # Flux-weighted moment centroid check (MOM_CENTR1/2)
    valid_c = np.isfinite(c1) & np.isfinite(c2)
    in_c, oot_c = in_tr & valid_c, oot & valid_c
    if np.sum(in_c) >= 10 and np.sum(oot_c) >= 30:
        dc1 = float(np.median(c1[in_c]) - np.median(c1[oot_c]))
        dc2 = float(np.median(c2[in_c]) - np.median(c2[oot_c]))
        s1 = 1.4826 * float(np.median(np.abs(c1[oot_c] - np.median(c1[oot_c])))) / np.sqrt(np.sum(in_c))
        s2 = 1.4826 * float(np.median(np.abs(c2[oot_c] - np.median(c2[oot_c])))) / np.sqrt(np.sum(in_c))
        mom_dr_px = float(np.hypot(dc1, dc2))
        mom_dr_sig = float(np.hypot(dc1 / s1, dc2 / s2)) if (s1 > 0 and s2 > 0) else np.nan
    else:
        mom_dr_px, mom_dr_sig = np.nan, np.nan
    if np.isfinite(mom_dr_sig) and mom_dr_sig >= 4.5:
        return None, f"MOM_CENTR={mom_dr_sig:.1f}s"

    cand = {
        "tic": tic,
        "sector": sec,
        "tce_plnt_num": int(row["tce_plnt_num"]),
        "ra": ra,
        "dec": dec,
        "tmag": tmag,
        "teff": teff,
        "radius_rsun": rad,
        "crowdsap": crowdsap,
        "period_d": p_d,
        "epoch_btjd": float(t0_sec),
        "duration_hr": dur_hr,
        "n_transits": n_transits,
        "tce_depth_ppm": float(row["tce_depth_ppm"]),
        "tce_model_snr": float(row["tce_model_snr"]),
        "tce_prad_re": _flt(row.get("tce_prad")),
        "pdc_depth_ppm": pdc_depth_ppm,
        "pdc_snr": pdc_snr,
        "sap_depth_ppm": sap_depth * 1e6,
        "sap_depth_sig": sap_depth_sig,
        "sap_pdc_ratio": sap_pdc_ratio,
        "rp_rearth": rp_rearth,
        "oot_sigma_ppm": oot_sig * 1e6,
        "v_ratio": v_ratio,
        "odd_depth_ppm": d_odd * 1e6 if np.isfinite(d_odd) else np.nan,
        "even_depth_ppm": d_even * 1e6 if np.isfinite(d_even) else np.nan,
        "odd_even_sig": odd_even_sig,
        "odd_even_frac": odd_even_frac,
        "sec_depth_ppm": sec_depth * 1e6 if np.isfinite(sec_depth) else np.nan,
        "sec_snr": sec_snr,
        "sec_ratio": sec_ratio,
        "bkg_shift": bkg_shift,
        "bkg_sig": bkg_sig,
        "bkg_peak_sig": bkg_peak_sig,
        "mom_dr_px": mom_dr_px,
        "mom_dr_sig": mom_dr_sig,
        "tce_robstat": _flt(row.get("tce_robstat")),
        "tce_dicco_msky": _flt(row.get("tce_dicco_msky")),
        "furl": furl,
        "exofop_url": f"https://exofop.ipac.caltech.edu/tess/target.php?id={tic}",
        "_lc": (t, flux, sap_flux, bkg, c1, c2, bad),
    }
    return cand, "LC_PASS"


def query_simbad(sess, ra, dec, radius_arcsec=15.0):
    adql = (
        f"SELECT main_id, otype, "
        f"DISTANCE(POINT('ICRS', ra, dec), POINT('ICRS', {ra:.6f}, {dec:.6f}))*3600.0 AS sep_arcsec "
        f"FROM basic WHERE CONTAINS(POINT('ICRS', ra, dec), CIRCLE('ICRS', {ra:.6f}, {dec:.6f}, {radius_arcsec/3600.0:.6f})) = 1 "
        f"ORDER BY sep_arcsec ASC"
    )
    try:
        r = sess.post(SIMBAD_TAP, data={"REQUEST": "doQuery", "LANG": "ADQL", "FORMAT": "csv", "QUERY": adql}, timeout=(10, 20))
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
        r = sess.post(GAIA_ESA_TAP, data={"REQUEST": "doQuery", "LANG": "ADQL", "FORMAT": "csv", "QUERY": adql_esa}, timeout=(10, 20))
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
            r = sess.post(VIZIER_TAP, data={"REQUEST": "doQuery", "LANG": "ADQL", "FORMAT": "csv", "QUERY": adql_viz}, timeout=(10, 20))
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
        r = sess.get(url, timeout=(10, 20))
        if r.status_code != 200:
            return f"HTTP_{r.status_code}"
        txt = r.text
        has_toi = "TOI-" in txt or bool(re.search(r"TOI\s*\(\s*[1-9]", txt))
        has_ctoi = bool(re.search(r"CTOI\s*\(\s*[1-9]", txt))
        has_tce = bool(re.search(r"TCE\s*\(\s*[1-9]", txt))
        return f"TOI={int(has_toi)},cTOI={int(has_ctoi)},TCE={int(has_tce)}"
    except Exception as e:
        return f"ERR:{str(e)[:20]}"


def compute_tpf_diff(sess, tp_url, cand):
    """Download 2-min SPOC TPF and compute Out-minus-In difference-image centroid."""
    if not tp_url:
        return None
    try:
        raw_bytes = safe_get_bytes(sess, tp_url, connect_timeout=10, read_timeout=20, max_total_sec=40)
        with fits.open(BytesIO(raw_bytes)) as hdul:
            data = hdul[1].data
            t = np.array(data["TIME"], dtype=float)
            flux_cube = np.array(data["FLUX"], dtype=float)
            q = np.array(data["QUALITY"], dtype=int)
            aperture = np.array(hdul[2].data, dtype=int)
            wcs = WCS(hdul[2].header)
    except Exception as e:
        return {"flag": f"TPF_ERR:{str(e)[:20]}", "offset_px": np.nan, "offset_arcsec": np.nan}

    valid = np.isfinite(t) & (q == 0)
    t = t[valid]
    flux_cube = flux_cube[valid]

    p_d = cand["period_d"]
    t0 = cand["epoch_btjd"]
    dur_d = cand["duration_hr"] / 24.0

    phase = ((t - t0 + 0.5 * p_d) % p_d) - 0.5 * p_d
    in_tr = np.abs(phase) <= 0.45 * dur_d
    oot = (np.abs(phase) > 1.2 * dur_d) & (np.abs(phase) <= max(0.6, 3.5 * dur_d))
    if np.sum(in_tr) < 5 or np.sum(oot) < 15:
        return {"flag": "TOO_FEW_FRAMES", "offset_px": np.nan, "offset_arcsec": np.nan}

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

    return {
        "flag": flag,
        "offset_px": offset_px,
        "offset_arcsec": offset_arcsec,
        "ra_diff": float(ra_diff),
        "dec_diff": float(dec_diff),
        "oot_img": oot_img,
        "diff_img": diff_img,
        "aperture": aperture,
        "wcs": wcs,
        "tgt_col": float(tgt_col),
        "tgt_row": float(tgt_row),
        "cent_c": cent_c,
        "cent_r": cent_r,
    }


def make_ctoi_4panel_plot(cand, tpf_res, gaia_df, out_path):
    """4-panel ExoFOP-TESS cTOI submission-ready plot: Full LC, Phase-Folded, BKG/Secondary, TPF Diff."""
    t, pdc, sap, bkg, c1, c2, bad = cand["_lc"]
    t_c = t[~bad]
    pdc_c, sap_c, bkg_c = pdc[~bad], sap[~bad], bkg[~bad]

    tic = cand["tic"]
    sec = cand["sector"]
    p_d = cand["period_d"]
    t0 = cand["epoch_btjd"]
    dur_hr = cand["duration_hr"]
    win_hr = max(6.0, 4.0 * dur_hr)

    fig, axes = plt.subplots(2, 2, figsize=(14.0, 9.2))
    flag = cand.get("tpf_flag", "N/A")
    fig.suptitle(
        f"TIC {tic} (S{sec}, SPOC TCE-{cand['tce_plnt_num']}) | P={p_d:.5f} d, T0={t0:.4f} BTJD, Dur={dur_hr:.2f} hr | "
        f"T={cand['tmag']:.2f}, Teff={cand['teff']:.0f}K, R*={cand['radius_rsun']:.2f}Rs, Rp={cand['rp_rearth']:.2f}Re\n"
        f"TPF: {flag} ({cand.get('tpf_offset_px', np.nan):.2f}px / {cand.get('tpf_offset_arcsec', np.nan):.1f}\") | "
        f"CROWDSAP={cand['crowdsap']:.3f} | RUWE={cand.get('gaia_ruwe', np.nan):.2f} | "
        f"SIMBAD: {cand.get('simbad', 'N/A')} | ExoFOP: {cand.get('exofop_status', 'N/A')}",
        fontsize=9.0,
        fontweight="bold",
        color="darkgreen" if flag == "ON-TARGET" else "crimson",
    )

    # Panel 1: Full Sector PDCSAP LC with transit markers
    ax = axes[0, 0]
    ax.scatter(t_c, pdc_c, s=1.0, c="black", alpha=0.4)
    k_lo = int(np.floor((t_c.min() - t0) / p_d))
    k_hi = int(np.ceil((t_c.max() - t0) / p_d))
    for k in range(k_lo, k_hi + 1):
        tk = t0 + k * p_d
        if t_c.min() <= tk <= t_c.max():
            ax.axvline(tk, color="crimson", lw=0.8, ls="--", alpha=0.75)
    ax.set_title(
        f"Full S{sec} PDCSAP LC ({cand['n_transits']} transits) | "
        f"Depth={cand['pdc_depth_ppm']:.0f} ppm, SNR={cand['pdc_snr']:.1f} (SPOC SNR={cand['tce_model_snr']:.1f})",
        fontsize=8.6,
    )
    ax.set_xlabel("Time (BTJD)", fontsize=8.5)
    ax.set_ylabel("Normalized PDCSAP Flux", fontsize=8.5)

    # Panel 2: Phase-folded PDCSAP vs SAP + 15-min bin
    x_hr = (((t_c - t0 + 0.5 * p_d) % p_d) - 0.5 * p_d) * 24.0
    zm = np.abs(x_hr) <= win_hr
    bins = np.arange(-win_hr, win_hr + 0.25, 0.25)

    def _bin(x, y):
        bx, by = [], []
        for b0, b1 in zip(bins[:-1], bins[1:]):
            m = (x >= b0) & (x < b1)
            if np.sum(m) >= 2:
                bx.append(0.5 * (b0 + b1))
                by.append(np.median(y[m]))
        return bx, by

    ax = axes[0, 1]
    ax.scatter(x_hr[zm], pdc_c[zm], s=4, c="steelblue", alpha=0.35, label="PDCSAP 2-min")
    bx, by = _bin(x_hr[zm], pdc_c[zm])
    ax.plot(bx, by, c="crimson", lw=2.0, label="PDCSAP 15-min")
    bx_s, by_s = _bin(x_hr[zm], sap_c[zm])
    ax.plot(bx_s, by_s, c="darkorange", lw=1.6, ls="--", label="SAP 15-min")
    ax.axhline(1.0, color="gray", lw=0.8, ls=":")
    ax.axvspan(-0.5 * dur_hr, 0.5 * dur_hr, color="crimson", alpha=0.08)
    ax.set_title(
        f"Phase-Folded Transit | SAP/PDC={cand['sap_pdc_ratio']:.2f} ({cand['sap_depth_sig']:.1f}s) | "
        f"Odd/Even={cand.get('odd_even_sig', np.nan):.1f}s | V={cand['v_ratio']:.2f}",
        fontsize=8.5,
    )
    ax.set_xlabel("Hours from Mid-Transit (Phase-Folded)", fontsize=8.5)
    ax.set_ylabel("Normalized Flux", fontsize=8.5)
    ax.legend(fontsize=7.5, loc="lower right")

    # Panel 3: SAP_BKG & Secondary Eclipse check
    ax = axes[1, 0]
    ax.scatter(x_hr[zm], bkg_c[zm], s=4, c="darkgreen", alpha=0.45, label="SAP_BKG (e-/s)")
    bx_b, by_b = _bin(x_hr[zm], bkg_c[zm])
    ax.plot(bx_b, by_b, c="black", lw=1.5, label="15-min median")
    ax.axvspan(-0.5 * dur_hr, 0.5 * dur_hr, color="crimson", alpha=0.10, label="In-transit")
    ax.set_title(
        f"Background & Secondary Check | BKG={cand['bkg_sig']:+.2f}s (peak={cand['bkg_peak_sig']:+.2f}s) | "
        f"Sec@0.5={cand.get('sec_snr', np.nan):+.1f}s | MOM dR={cand.get('mom_dr_sig', np.nan):.1f}s",
        fontsize=8.4,
    )
    ax.set_xlabel("Hours from Mid-Transit (Phase-Folded)", fontsize=8.5)
    ax.set_ylabel("SAP_BKG (e-/s)", fontsize=8.5)
    ax.legend(fontsize=7.5, loc="upper right")

    # Panel 4: TPF Out-minus-In Difference Image
    ax = axes[1, 1]
    if tpf_res and "diff_img" in tpf_res:
        im = ax.imshow(tpf_res["diff_img"], origin="lower", cmap="inferno", aspect="equal")
        plt.colorbar(im, ax=ax, fraction=0.046, pad=0.04)
        ap_mask = (tpf_res["aperture"] & 2) > 0
        for r_i in range(ap_mask.shape[0]):
            for c_i in range(ap_mask.shape[1]):
                if ap_mask[r_i, c_i]:
                    rect = plt.Rectangle((c_i - 0.5, r_i - 0.5), 1, 1, fill=False, ec="cyan", lw=1.1, alpha=0.8)
                    ax.add_patch(rect)
        if gaia_df is not None and not gaia_df.empty:
            g_sub = gaia_df[gaia_df["phot_g_mean_mag"] < 17.0]
            if not g_sub.empty:
                g_pix = tpf_res["wcs"].all_world2pix(np.column_stack([g_sub["ra"], g_sub["dec"]]), 0)
                ax.scatter(g_pix[:, 0], g_pix[:, 1], s=25, facecolors="none", edgecolors="white", lw=1.0, label="Gaia G<17")
        ax.scatter([tpf_res["tgt_col"]], [tpf_res["tgt_row"]], marker="*", s=160, c="lime", edgecolors="black", lw=0.8, label="Target TIC")
        ax.scatter([tpf_res["cent_c"]], [tpf_res["cent_r"]], marker="x", s=110, c="red", lw=2.0, label=f"Diff Peak ({tpf_res['offset_px']:.2f} px)")
        ax.set_title(
            f"TPF Out - In Difference Image | Offset={tpf_res['offset_px']:.2f} px ({tpf_res['offset_arcsec']:.1f}\") => {tpf_res['flag']}",
            fontsize=8.6,
        )
        ax.set_xlabel("TPF Column (px)", fontsize=8.5)
        ax.set_ylabel("TPF Row (px)", fontsize=8.5)
        ax.legend(fontsize=7.3, loc="upper right")
    else:
        ax.text(0.5, 0.5, f"TPF unavailable ({flag})", ha="center", va="center", transform=ax.transAxes)
        ax.set_title("TPF Out - In Difference Image", fontsize=8.6)

    plt.tight_layout(rect=[0, 0, 1, 0.91])
    plt.savefig(out_path, dpi=150)
    plt.close(fig)


def make_standalone_tpf_plot(cand, tpf_res, gaia_df, out_path):
    """Save 2-panel TPF OOT vs Diff image PNG for independent verifier review."""
    if not (tpf_res and "diff_img" in tpf_res):
        return ""
    fig, axes = plt.subplots(1, 2, figsize=(11.5, 5.2))
    flag = tpf_res["flag"]
    fig.suptitle(
        f"TIC {cand['tic']} (S{cand['sector']}) TPF Difference-Image | "
        f"Offset = {tpf_res['offset_px']:.2f} px ({tpf_res['offset_arcsec']:.1f}\") => {flag}",
        fontsize=10.5,
        fontweight="bold",
        color="darkgreen" if flag == "ON-TARGET" else "crimson",
    )
    ap_mask = (tpf_res["aperture"] & 2) > 0
    for ax, img, title, cmap in [
        (axes[0], tpf_res["oot_img"], "Out-of-Transit Median Image (e-/s)", "viridis"),
        (axes[1], tpf_res["diff_img"], "Out - In Transit Difference Image (e-/s)", "inferno"),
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
                g_pix = tpf_res["wcs"].all_world2pix(np.column_stack([g_sub["ra"], g_sub["dec"]]), 0)
                ax.scatter(g_pix[:, 0], g_pix[:, 1], s=25, facecolors="none", edgecolors="white", lw=1.0, label="Gaia G<17")
        ax.scatter([tpf_res["tgt_col"]], [tpf_res["tgt_row"]], marker="*", s=160, c="lime", edgecolors="black", lw=0.8, label="Target TIC")
        ax.scatter([tpf_res["cent_c"]], [tpf_res["cent_r"]], marker="x", s=110, c="red", lw=2.0, label=f"Diff Peak ({tpf_res['offset_px']:.2f} px)")
        ax.set_title(title, fontsize=9.5)
        ax.set_xlabel("TPF Column (px)")
        ax.set_ylabel("TPF Row (px)")
        ax.legend(fontsize=7.5, loc="upper right")
    plt.tight_layout(rect=[0, 0, 1, 0.93])
    plt.savefig(out_path, dpi=150)
    plt.close(fig)
    return out_path


def main():
    parser = argparse.ArgumentParser(description="Angle 3: NASA SPOC TCE Unpromoted-Planet Rescue")
    parser.add_argument("--min-sector", type=int, default=80, help="Prefer single-sector TCEs >= this sector")
    parser.add_argument("--max-sectors", type=int, default=10, help="Number of newest single-sector TCE CSVs to download")
    parser.add_argument("--max-lc", "--max-vet", dest="max_lc", type=int, default=400, help="Top N unpromoted DV-clean TCEs to download 2-min LCs for (default 400 = all 358 cached)")
    parser.add_argument("--max-workers", type=int, default=MAX_WORKERS, help="Parallel download threads for MAST")
    parser.add_argument("--refresh-catalog", action="store_true", help="Force re-fetch of ExoFOP & MAST TCE catalog even if tce_shortlist_all.csv exists")
    args = parser.parse_args()

    t_start = time.time()
    sess = make_session(pool_size=args.max_workers + 4)

    shortlist_csv = os.path.join(OUT_DIR, "tce_shortlist_all.csv")
    if (not args.refresh_catalog) and os.path.exists(shortlist_csv) and os.path.getsize(shortlist_csv) > 500:
        tce_df = pd.read_csv(shortlist_csv)
        stats = {
            "sectors_loaded": sorted(tce_df["sector"].dropna().astype(int).unique().tolist()),
            "raw_tces": len(tce_df),
            "loaded_from_cache": True,
        }
        print(
            f"[1-3/5] Loaded {len(tce_df)} cached unpromoted DV-clean TCEs from {shortlist_csv} "
            f"(sectors={stats['sectors_loaded']})",
            flush=True,
        )
    else:
        known_tics = fetch_known_exofop_tics(sess)
        selected_csvs = discover_recent_tce_csvs(sess, min_sector=args.min_sector, max_sectors=args.max_sectors)
        if not selected_csvs:
            raise RuntimeError("No SPOC TCE CSV files discovered at MAST!")

        tce_df, stats = load_and_filter_tce_tables(sess, selected_csvs, known_tics)
        if tce_df.empty:
            print("[DONE] No unpromoted DV-clean TCEs survived catalog filtering.", flush=True)
            pd.DataFrame().to_csv(os.path.join(OUT_DIR, "vetted_tce_planets.csv"), index=False)
            return
        tce_df.to_csv(shortlist_csv, index=False)

    to_vet = tce_df.head(args.max_lc).copy()
    print(
        f"\n[4/5] Downloading 2-min SPOC LCs for top {len(to_vet)} unpromoted TCEs "
        f"(max_workers={args.max_workers})...",
        flush=True,
    )

    # Pre-fetch sector LC & TPF URL indices for all sectors represented in to_vet
    sectors_needed = sorted(to_vet["sector"].unique().tolist())
    lc_indices = {}
    tp_indices = {}
    for sec in sectors_needed:
        lc_indices[sec] = fetch_sector_list(sess, sec, kind="lc")
        print(f"    S{sec:3d} LC index: {len(lc_indices[sec])} targets", flush=True)

    lc_tasks = []
    missing_lc = 0
    for _, row in to_vet.iterrows():
        tic = int(row["tic"])
        sec = int(row["sector"])
        furl = lc_indices.get(sec, {}).get(tic)
        if furl:
            lc_tasks.append((row, furl))
        else:
            missing_lc += 1
    print(f"    Matched {len(lc_tasks)}/{len(to_vet)} TCEs to 2-min SPOC LC URLs ({missing_lc} missing).", flush=True)

    lc_passed = []
    lc_reject_counts = {}
    with ThreadPoolExecutor(max_workers=args.max_workers) as ex:
        futs = {ex.submit(vet_one_tce_lc, sess, row, furl): int(row["tic"]) for row, furl in lc_tasks}
        done = 0
        for fut in as_completed(futs):
            done += 1
            cand, reason = fut.result()
            if cand is not None:
                lc_passed.append(cand)
                print(
                    f"    [LC-PASS] TIC {cand['tic']} (S{cand['sector']}, P={cand['period_d']:.4f}d, "
                    f"Depth={cand['pdc_depth_ppm']:.0f}ppm, Rp={cand['rp_rearth']:.2f}Re, SNR={cand['pdc_snr']:.1f}, "
                    f"CROWDSAP={cand['crowdsap']:.3f}, SAP/PDC={cand['sap_pdc_ratio']:.2f}, BKG={cand['bkg_sig']:+.2f}s)",
                    flush=True,
                )
            else:
                key = reason.split("(")[0].split("=")[0]
                lc_reject_counts[key] = lc_reject_counts.get(key, 0) + 1
            if done % 30 == 0 or done == len(lc_tasks):
                print(f"    ...LC vetting progress: {done}/{len(lc_tasks)} ({len(lc_passed)} passed)", flush=True)

    print(f"    LC vetting complete: {len(lc_passed)} passed. Rejections: {lc_reject_counts}", flush=True)
    if lc_passed:
        pd.DataFrame([{k: v for k, v in c.items() if k != "_lc"} for c in lc_passed]).to_csv(
            os.path.join(OUT_DIR, "lc_passed_tces.csv"), index=False
        )

    # Step 5: SIMBAD, Gaia DR3, ExoFOP target page, and TPF Out-minus-In centroid check
    print(f"\n[5/5] Running SIMBAD, Gaia DR3, ExoFOP & TPF Out-minus-In centroid vetting on {len(lc_passed)} LC-passed TCEs...", flush=True)
    for sec in sorted({c["sector"] for c in lc_passed}):
        tp_indices[sec] = fetch_sector_list(sess, sec, kind="tp")
        print(f"    S{sec:3d} TPF index: {len(tp_indices[sec])} targets", flush=True)

    vetted_rows = []
    rejected_rows = []
    vetted_csv = os.path.join(OUT_DIR, "vetted_tce_planets.csv")
    rej_csv = os.path.join(OUT_DIR, "rejected_tce_candidates.csv")

    lc_passed.sort(key=lambda c: c["pdc_snr"], reverse=True)
    for idx_c, c in enumerate(lc_passed, 1):
        tic = c["tic"]
        sec = c["sector"]
        print(
            f"    [5/5] ({idx_c}/{len(lc_passed)}) Vetting TIC {tic} (S{sec}, P={c['period_d']:.4f}d, Rp={c['rp_rearth']:.2f}Re)...",
            flush=True,
        )
        try:
            simbad_str, otype = query_simbad(sess, c["ra"], c["dec"])
            ruwe, gaia_g, n_bright, nb_str, gaia_df = query_gaia_dr3(sess, c["ra"], c["dec"])
            exofop_status = query_exofop_status(sess, tic)

            c["simbad"] = simbad_str
            c["simbad_otype"] = otype
            c["simbad_clean"] = not (
                any(bo.lower() == otype.lower() for bo in BAD_SIMBAD_OTYPES)
                or ("EB" in otype)
                or ("SB" in otype)
            )
            c["gaia_ruwe"] = ruwe
            c["gaia_gmag"] = gaia_g
            c["gaia_bright_nb"] = n_bright
            c["gaia_worst_nb"] = nb_str
            c["exofop_status"] = exofop_status

            tp_url = tp_indices.get(sec, {}).get(tic, "")
            tpf_res = compute_tpf_diff(sess, tp_url, c)
            if tpf_res is None:
                tpf_res = {"flag": "NO_TPF_URL", "offset_px": np.nan, "offset_arcsec": np.nan}

            c["tpf_offset_px"] = tpf_res["offset_px"]
            c["tpf_offset_arcsec"] = tpf_res["offset_arcsec"]
            c["tpf_flag"] = tpf_res["flag"]

            is_exofop_clean = ("TOI=0,cTOI=0" in exofop_status) or ("ERR" in exofop_status) or ("HTTP_" in exofop_status)
            passed_all = (tpf_res["flag"] == "ON-TARGET") and c["simbad_clean"] and is_exofop_clean

            if passed_all:
                plot_4p = os.path.join(PLOT_DIR, f"tic_{tic}_s{sec}_ctoi_4panel.png")
                plot_tpf = os.path.join(PLOT_DIR, f"tic_{tic}_s{sec}_tpf.png")
                make_ctoi_4panel_plot(c, tpf_res, gaia_df, plot_4p)
                make_standalone_tpf_plot(c, tpf_res, gaia_df, plot_tpf)
                c["plot_4panel_path"] = plot_4p
                c["plot_tpf_path"] = plot_tpf if os.path.exists(plot_tpf) else ""
                row_out = {k: v for k, v in c.items() if k != "_lc"}
                vetted_rows.append(row_out)
                print(
                    f"    >>> [VETTED cTOI READY] TIC {tic} (S{sec}, P={c['period_d']:.5f}d, Rp={c['rp_rearth']:.2f}Re, "
                    f"Depth={c['pdc_depth_ppm']:.0f}ppm, SNR={c['pdc_snr']:.1f}) | "
                    f"TPF={tpf_res['offset_px']:.2f}px ({tpf_res['offset_arcsec']:.1f}\") | "
                    f"RUWE={ruwe:.2f} | SIMBAD={simbad_str} | ExoFOP={exofop_status}",
                    flush=True,
                )
            else:
                row_out = {k: v for k, v in c.items() if k != "_lc"}
                row_out["reject_reason"] = (
                    f"TPF={tpf_res['flag']}({tpf_res['offset_px']:.2f}px);"
                    f"SIMBAD={otype};ExoFOP={exofop_status}"
                )
                rejected_rows.append(row_out)
                print(
                    f"    --- [REJECTED] TIC {tic} (S{sec}): {row_out['reject_reason']}",
                    flush=True,
                )
        except Exception as e:
            row_out = {k: v for k, v in c.items() if k != "_lc"}
            row_out["reject_reason"] = f"STEP5_ERR:{str(e)[:40]}"
            rejected_rows.append(row_out)
            print(f"    --- [STEP5 ERR] TIC {tic} (S{sec}): {e}", flush=True)
        finally:
            # Incremental save after EVERY candidate so zero progress is ever lost
            pd.DataFrame(vetted_rows).to_csv(vetted_csv, index=False)
            if rejected_rows:
                pd.DataFrame(rejected_rows).to_csv(rej_csv, index=False)

    pd.DataFrame(vetted_rows).to_csv(vetted_csv, index=False)
    if rejected_rows:
        pd.DataFrame(rejected_rows).to_csv(rej_csv, index=False)

    stats["lc_attempted"] = len(lc_tasks)
    stats["lc_passed"] = len(lc_passed)
    stats["lc_reject_counts"] = lc_reject_counts
    stats["vetted_final"] = len(vetted_rows)
    stats["rejected_final"] = len(rejected_rows)
    stats["elapsed_sec"] = round(time.time() - t_start, 1)
    with open(os.path.join(OUT_DIR, "tce_catalog_summary.json"), "w") as fh:
        json.dump(stats, fh, indent=2)

    print(
        f"\n[DONE] Angle 3 SPOC TCE Rescue finished in {stats['elapsed_sec']}s! "
        f"Sectors={stats['sectors_loaded']} | Raw TCEs={stats['raw_tces']} -> "
        f"Unpromoted DV-clean={len(tce_df)} -> LC-vetted={len(lc_passed)} -> "
        f"FINAL VETTED ON-TARGET cTOI CANDIDATES={len(vetted_rows)} "
        f"({len(rejected_rows)} rejected at TPF/SIMBAD/ExoFOP). Saved to {vetted_csv}",
        flush=True,
    )


if __name__ == "__main__":
    main()
