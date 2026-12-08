#!/usr/bin/env python3
"""
Round 3 Variable Star & Eclipsing Binary Pipeline:
  Part 1: Finish VSX-ready characterization of Gaia DR3 4093079235917853184 (G=14.67, 24.4" E of TIC 140889464 in S92)
          via S92 TPF peak-pixel (row=3, col=4) extraction, P=1.955996d vs 3.911992d odd/even test,
          secondary eclipse search, AAVSO VSX 0-record check, and VSX-ready PNG + JSON.
  Part 2: Scan 2,000 fresh non-TOI/cTOI 2-min SPOC targets in the newest populated TESS sector (95, 94, 93, 90)
          with CROWDSAP >= 0.85, SAP/PDC >= 0.45, mom_dr_sig < 4.0, strict detached EA morphology (down_asym > 3.0),
          inline Harvard SIMBAD + AAVSO VSX API (ONLY 0-record uncatalogued EAs within 15"), TPF on-target check,
          and VSX-ready phase PNGs + CSV.
"""

import os
import re
import json
import time
import warnings
from io import BytesIO, StringIO
from concurrent.futures import ThreadPoolExecutor, as_completed

warnings.filterwarnings("ignore")

import numpy as np
import pandas as pd
import requests
from astropy.io import fits
from astropy.wcs import WCS
from astropy.timeseries import LombScargle, BoxLeastSquares
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

BASE_DIR = "/Users/a2251/.gemini/antigravity/scratch/astro-hunter/swarm_variables"
OUT_DIR = os.path.join(BASE_DIR, "round3")
PLOT_DIR = os.path.join(OUT_DIR, "plots")
os.makedirs(PLOT_DIR, exist_ok=True)

SESSION = requests.Session()
SESSION.headers.update({"User-Agent": "AstroHunter-VariableStars-R3/1.0"})

SKIP_TICS = {419729543}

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
    """Query AAVSO VSX JSON API with 1 retry; returns list of parsed objects or None on error."""
    url = "https://www.aavso.org/vsx/index.php"
    params = {
        "view": "api.list",
        "ra": f"{ra:.6f}",
        "dec": f"{dec:.6f}",
        "radius": f"{radius_deg:.5f}",
        "format": "json",
    }
    for _ in range(2):
        try:
            r = requests.get(url, params=params, timeout=25, headers={"User-Agent": "AstroHunter-R3/1.0"})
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
            time.sleep(0.8)
    return None


def query_gaia_esa(ra, dec, radius_arcsec=42.0, g_max=19.0):
    r_deg = radius_arcsec / 3600.0
    adql = f"""
    SELECT TOP 25
        source_id, ra, dec, phot_g_mean_mag, bp_rp, parallax, ruwe, teff_gspphot,
        DISTANCE(POINT('ICRS', ra, dec), POINT('ICRS', {ra:.6f}, {dec:.6f})) * 3600.0 AS sep_arcsec
    FROM gaiadr3.gaia_source
    WHERE 1=CONTAINS(POINT('ICRS', ra, dec), CIRCLE('ICRS', {ra:.6f}, {dec:.6f}, {r_deg:.6f}))
      AND phot_g_mean_mag < {g_max}
    ORDER BY sep_arcsec ASC
    """
    try:
        r = requests.post(
            "https://gea.esac.esa.int/tap-server/tap/sync",
            data={"REQUEST": "doQuery", "LANG": "ADQL", "FORMAT": "csv", "QUERY": adql},
            timeout=25,
        )
        if r.status_code == 200 and r.text.strip():
            return pd.read_csv(StringIO(r.text))
    except Exception:
        pass
    return pd.DataFrame()


# ==============================================================================
# PART 1: FINISH GAIA DR3 4093079235917853184 (24.4" E OF TIC 140889464, S92)
# ==============================================================================
def run_part1_gaia_neb():
    print("=" * 74, flush=True)
    print("[PART 1] Characterizing Gaia DR3 4093079235917853184 (S92 TPF of TIC 140889464)", flush=True)
    print("=" * 74, flush=True)

    tic_parent = 140889464
    gaia_id_target = "4093079235917853184"
    ra_neb, dec_neb = 277.2066, -19.1780
    p1_init = 1.955996
    t0_init = 3804.7342  # BTJD

    # 1.1 Download S92 TPF for TIC 140889464
    tp_idx_url = "https://archive.stsci.edu/missions/tess/download_scripts/sector/tesscurl_sector_92_tp.sh"
    r_idx = SESSION.get(tp_idx_url, timeout=30)
    r_idx.raise_for_status()
    m = re.search(rf"(https://\S+tess\d+-s0092-0*{tic_parent}-\d+-[a-z]_tp\.fits)", r_idx.text)
    if not m:
        print("  ERROR: TIC 140889464 not found in tesscurl_sector_92_tp.sh!", flush=True)
        return None
    tpf_url = m.group(1)
    print(f"  [1.1] Downloading S92 TPF: {tpf_url}", flush=True)
    r_tpf = SESSION.get(tpf_url, timeout=90)
    r_tpf.raise_for_status()

    with fits.open(BytesIO(r_tpf.content)) as htpf:
        d = htpf[1].data
        t = np.array(d["TIME"], dtype=float)
        flux_cube = np.array(d["FLUX"], dtype=float)
        q = np.array(d["QUALITY"], dtype=int)
        ap_mask = np.array(htpf[2].data, dtype=int)
        wcs = WCS(htpf[2].header)

    good = np.isfinite(t) & (q == 0) & np.all(np.isfinite(flux_cube), axis=(1, 2))
    t = t[good]
    flux_cube = flux_cube[good]
    nrow, ncol = flux_cube.shape[1], flux_cube.shape[2]
    print(f"  [1.2] Loaded S92 TPF: {len(t)} cadences, shape={nrow}x{ncol}", flush=True)

    # Compute Out-minus-In eclipse difference image at P1
    ph_c1 = ((t - t0_init + 0.5 * p1_init) % p1_init) / p1_init - 0.5
    in_ecl = np.abs(ph_c1 * p1_init * 24.0) < 0.85
    out_ecl = (np.abs(ph_c1 * p1_init * 24.0) > 2.5) & (np.abs(ph_c1 * p1_init * 24.0) < 12.0)
    mean_img = np.nanmedian(flux_cube[out_ecl], axis=0)
    in_img = np.nanmedian(flux_cube[in_ecl], axis=0)
    diff_img = mean_img - in_img

    peak_r, peak_c = np.unravel_index(np.nanargmax(diff_img), diff_img.shape)
    print(f"  [1.3] Auto diff-image peak pixel: (row={peak_r}, col={peak_c}); requested target pixel: (row=3, col=4)", flush=True)

    # Use requested pixel (3, 4) if within bounds (and log diff peak pixel too)
    use_r, use_c = (3, 4) if (3 < nrow and 4 < ncol) else (int(peak_r), int(peak_c))
    # Background subtraction from faintest 15% of pixels in TPF per cadence
    bkg = np.percentile(flux_cube, 15, axis=(1, 2))
    f_pix = flux_cube[:, use_r, use_c] - bkg
    # Normalize by 80th percentile
    f_norm = f_pix / np.nanpercentile(f_pix, 80)

    # Fit individual eclipse mid-times across S92 for exact P1 and T0!
    n_min = int(np.floor((t.min() - t0_init) / p1_init)) - 1
    n_max = int(np.ceil((t.max() - t0_init) / p1_init)) + 1
    epochs, mid_times, depths_ind = [], [], []
    for n in range(n_min, n_max + 1):
        t_pred = t0_init + n * p1_init
        m_win = (t > t_pred - 0.12) & (t < t_pred + 0.12)
        m_oot = ((t > t_pred - 0.35) & (t < t_pred - 0.12)) | ((t > t_pred + 0.12) & (t < t_pred + 0.35))
        if np.sum(m_win) >= 20 and np.sum(m_oot) >= 30:
            base = float(np.nanmedian(f_norm[m_oot]))
            sub_t = t[m_win]
            sub_f = f_norm[m_win] / base
            dip = np.clip(1.0 - sub_f, 0, None)
            if np.max(dip) > 0.005:
                tc = float(np.sum(sub_t * dip**2) / np.sum(dip**2))
                core = np.abs(sub_t - tc) < 0.025
                dc = float(1.0 - np.nanmedian(sub_f[core])) if np.sum(core) >= 5 else float(np.max(dip))
                epochs.append(n)
                mid_times.append(tc)
                depths_ind.append(dc)

    if len(epochs) >= 3:
        en_a = np.array(epochs, dtype=float)
        tc_a = np.array(mid_times, dtype=float)
        coeffs, cov = np.polyfit(en_a, tc_a, 1, cov=True)
        p1_ref, t0_ref = float(coeffs[0]), float(coeffs[1])
        p1_err = float(np.sqrt(cov[0, 0]))
        t0_err = float(np.sqrt(cov[1, 1]))
    else:
        p1_ref, t0_ref, p1_err, t0_err = p1_init, t0_init, np.nan, np.nan

    # Test P1 (1.955996d) vs P2 (2*P1 = 3.911992d): odd vs even depths + errors!
    p2_ref = 2.0 * p1_ref
    ph2 = ((t - t0_ref) % p2_ref) / p2_ref
    ph2_c = ((t - t0_ref + 0.5 * p2_ref) % p2_ref) / p2_ref - 0.5
    m_even = np.abs(ph2_c * p2_ref * 24.0) < 0.70
    m_odd = np.abs((ph2 - 0.5) * p2_ref * 24.0) < 0.70
    m_oot2 = (np.abs(ph2_c * p2_ref * 24.0) > 2.5) & (np.abs((ph2 - 0.5) * p2_ref * 24.0) > 2.5)
    oot_med = float(np.nanmedian(f_norm[m_oot2]))
    f_norm = f_norm / oot_med

    def _depth_and_err(mask):
        vals = 1.0 - f_norm[mask]
        d_med = float(np.nanmedian(vals))
        mad = 1.4826 * float(np.nanmedian(np.abs(vals - d_med)))
        err = mad / np.sqrt(max(len(vals), 1))
        return d_med, err

    d_even, e_even = _depth_and_err(m_even)
    d_odd, e_odd = _depth_and_err(m_odd)
    oe_diff_sig = abs(d_even - d_odd) / max(np.hypot(e_even, e_odd), 1e-6)

    # Check phase 0.5 of P1 (and full [0.15, 0.85] of P1 for eccentric secondary!)
    ph1 = ((t - t0_ref) % p1_ref) / p1_ref
    ph1_c = ((t - t0_ref + 0.5 * p1_ref) % p1_ref) / p1_ref - 0.5
    d_p1_pri, e_p1_pri = _depth_and_err(np.abs(ph1_c * p1_ref * 24.0) < 0.70)
    d_p1_sec05, e_p1_sec05 = _depth_and_err(np.abs((ph1 - 0.5) * p1_ref * 24.0) < 0.70)
    p1_sec05_sig = d_p1_sec05 / max(e_p1_sec05, 1e-6)

    # Scan full [0.15, 0.85] of P1 in 100 bins to catch any eccentric secondary
    edges1 = np.linspace(0, 1, 101)
    bc1 = 0.5 * (edges1[:-1] + edges1[1:])
    bm1 = np.array([np.nanmedian(f_norm[(ph1 >= edges1[i]) & (ph1 < edges1[i + 1])]) for i in range(100)])
    sec_zone = (bc1 >= 0.15) & (bc1 <= 0.85) & np.isfinite(bm1)
    best_s_i = np.where(sec_zone)[0][int(np.nanargmin(bm1[sec_zone]))]
    p1_max_sec_ph = float(bc1[best_s_i])
    p1_max_sec_d = max(0.0, 1.0 - float(bm1[best_s_i]))

    # Decide best orbital period: prefer P2 (3.912d) if odd/even differ by > 3.5 sigma, else P1 (1.956d)
    if oe_diff_sig >= 3.5 and abs(d_even - d_odd) / max(d_even, d_odd, 1e-4) >= 0.08:
        best_p = p2_ref
        best_p_err = 2.0 * p1_err if np.isfinite(p1_err) else np.nan
        best_t0 = t0_ref if d_even >= d_odd else t0_ref + p1_ref
        pri_d, sec_d, sec_ph = max(d_even, d_odd), min(d_even, d_odd), 0.5000
        period_verdict = f"P = 2*P1 = {p2_ref:.6f} d (odd/even differ by {oe_diff_sig:.1f} sigma!)"
    else:
        best_p = p1_ref
        best_p_err = p1_err
        best_t0 = t0_ref
        pri_d, sec_d, sec_ph = d_p1_pri, max(0.0, d_p1_sec05), (0.5000 if p1_sec05_sig >= 3.0 else p1_max_sec_ph)
        period_verdict = f"P = P1 = {p1_ref:.6f} d (odd/even consistent at {oe_diff_sig:.1f} sigma; check 2xP={p2_ref:.6f}d if equal-depth EB)"

    # Measure primary eclipse duration (where binned flux < 1 - 0.15 * pri_d)
    ph_best_c = ((t - best_t0 + 0.5 * best_p) % best_p) / best_p - 0.5
    in_dur = (np.abs(ph_best_c * best_p * 24.0) < 4.0) & (f_norm < 1.0 - 0.25 * pri_d)
    if np.sum(in_dur) >= 10:
        dur_hr = float(np.percentile(ph_best_c[in_dur] * best_p * 24.0, 97) - np.percentile(ph_best_c[in_dur] * best_p * 24.0, 3))
    else:
        dur_hr = 2.0
    dur_pct_p = (dur_hr / 24.0) / best_p * 100.0

    # Check AAVSO VSX API + Harvard SIMBAD + ESA Gaia DR3 at RA=277.2066, Dec=-19.1780
    vsx_res = query_vsx_api(ra_neb, dec_neb, radius_deg=0.015)
    vsx_close15 = [v for v in (vsx_res or []) if v["sep_arcsec"] <= 15.0]
    sim_res = query_simbad(ra_neb, dec_neb, radius_arcsec=10.0)
    gdf = query_gaia_esa(ra_neb, dec_neb, radius_arcsec=15.0, g_max=17.5)
    gaia_exact = {}
    if len(gdf) > 0:
        g0 = gdf.iloc[0]
        gaia_exact = {
            "source_id": str(int(g0["source_id"])),
            "ra": round(float(g0["ra"]), 6),
            "dec": round(float(g0["dec"]), 6),
            "gmag": round(float(g0["phot_g_mean_mag"]), 3),
            "bp_rp": round(float(g0["bp_rp"]), 3) if pd.notna(g0["bp_rp"]) else np.nan,
            "parallax": round(float(g0["parallax"]), 3) if pd.notna(g0["parallax"]) else np.nan,
            "ruwe": round(float(g0["ruwe"]), 3) if pd.notna(g0["ruwe"]) else np.nan,
        }
        ra_neb, dec_neb = gaia_exact["ra"], gaia_exact["dec"]

    print(f"  [1.4] {period_verdict}", flush=True)
    print(f"        Peak pixel ({use_r},{use_c}): Pri={pri_d*100:.2f}%, Even={d_even*100:.2f}±{e_even*100:.2f}%, Odd={d_odd*100:.2f}±{e_odd*100:.2f}% (diff={oe_diff_sig:.1f}sig)", flush=True)
    print(f"        P1 Sec@0.5: {d_p1_sec05*100:.2f}±{e_p1_sec05*100:.2f}% ({p1_sec05_sig:.1f}sig) | Dur~{dur_hr:.2f}h ({dur_pct_p:.2f}% P)", flush=True)
    print(f"        VSX (<15\"): {len(vsx_close15)} matches | SIMBAD (<10\"): {sim_res}", flush=True)

    # Plot 3-panel VSX-ready figure
    fig, axes = plt.subplots(1, 3, figsize=(15.5, 4.8))
    ax0, ax1, ax2 = axes

    im = ax0.imshow(diff_img, origin="lower", cmap="magma")
    plt.colorbar(im, ax=ax0, fraction=0.046)
    ap_sel = (ap_mask & 2) > 0
    for r_i in range(nrow):
        for c_i in range(ncol):
            if ap_sel[r_i, c_i]:
                ax0.add_patch(plt.Rectangle((c_i - 0.5, r_i - 0.5), 1, 1, fill=False, ec="cyan", lw=1.0))
    px_c, px_r = wcs.all_world2pix([ra_neb], [dec_neb], 0)
    ax0.scatter(px_c, px_r, marker="+", s=180, c="lime", lw=2.2, label="Gaia DR3 4093079235917853184")
    ax0.set_title(f"S92 Diff Image (Out - In)\nPeak ({peak_r},{peak_c}) | Used ({use_r},{use_c})", fontsize=9.5)
    ax0.set_xlabel("TPF Col")
    ax0.set_ylabel("TPF Row")
    ax0.legend(fontsize=7.5, loc="upper right")

    ph_best = ((t - best_t0) % best_p) / best_p
    ax1.scatter(ph_best, f_norm, s=1.5, c="steelblue", alpha=0.35, rasterized=True)
    edges = np.linspace(0, 1, 121)
    bc = 0.5 * (edges[:-1] + edges[1:])
    bm = [np.nanmedian(f_norm[(ph_best >= edges[i]) & (ph_best < edges[i + 1])]) for i in range(120)]
    ax1.plot(bc, bm, c="crimson", lw=1.8)
    ax1.set_xlim(0, 1)
    ax1.set_xlabel(f"Phase (P = {best_p:.6f} d)")
    ax1.set_ylabel("Peak-Pixel Norm. Flux")
    ax1.set_title(f"Gaia DR3 {gaia_id_target} (G=14.67)\nBJD0={best_t0+2457000:.5f} | VSX(<15\")={len(vsx_close15)}", fontsize=9.5)

    # Panel 3: Odd vs Even Eclipse Overlay (at P2 = 3.912 d)
    m_ev_z = np.abs(ph2_c * p2_ref * 24.0) < 3.5
    m_od_z = np.abs((ph2 - 0.5) * p2_ref * 24.0) < 3.5
    ax2.scatter(ph2_c[m_ev_z] * p2_ref * 24.0, f_norm[m_ev_z], s=4, c="navy", alpha=0.5, label=f"Even ({d_even*100:.2f}%)", rasterized=True)
    ax2.scatter((ph2[m_od_z] - 0.5) * p2_ref * 24.0, f_norm[m_od_z], s=4, c="crimson", alpha=0.45, label=f"Odd ({d_odd*100:.2f}%)", rasterized=True)
    ax2.set_xlim(-3.5, 3.5)
    ax2.set_xlabel("Hours from Eclipse Center")
    ax2.set_ylabel("Peak-Pixel Norm. Flux")
    ax2.set_title(f"Even vs Odd Overlay (diff={oe_diff_sig:.1f}σ)\nDur~{dur_hr:.2f}h ({dur_pct_p:.1f}%P) | P1 Sec@0.5={d_p1_sec05*100:.2f}%", fontsize=9)
    ax2.legend(fontsize=8, loc="lower right")

    plt.tight_layout()
    out_png = os.path.join(PLOT_DIR, "gaia_4093079235917853184_vsx_ready.png")
    plt.savefig(out_png, dpi=140, bbox_inches="tight")
    plt.close(fig)

    summary = {
        "gaia_source_id": gaia_id_target,
        "ra_deg": ra_neb,
        "dec_deg": dec_neb,
        "gaia_info": gaia_exact,
        "parent_tic": tic_parent,
        "peak_pixel_used": [use_r, use_c],
        "auto_diff_peak_pixel": [int(peak_r), int(peak_c)],
        "n_eclipses_fitted": len(epochs),
        "p1_refined_d": round(p1_ref, 6),
        "p1_err_d": round(p1_err, 6) if np.isfinite(p1_err) else np.nan,
        "p2_refined_d": round(p2_ref, 6),
        "best_period_d": round(best_p, 6),
        "best_period_err_d": round(best_p_err, 6) if np.isfinite(best_p_err) else np.nan,
        "epoch_btjd": round(best_t0, 5),
        "epoch_bjd_tdb": round(best_t0 + 2457000.0, 5),
        "epoch_err_d": round(t0_err, 5) if np.isfinite(t0_err) else np.nan,
        "peak_pix_even_depth_pct": round(d_even * 100.0, 3),
        "peak_pix_odd_depth_pct": round(d_odd * 100.0, 3),
        "odd_even_diff_sigma": round(oe_diff_sig, 2),
        "p1_sec05_depth_pct": round(d_p1_sec05 * 100.0, 3),
        "p1_sec05_sigma": round(p1_sec05_sig, 2),
        "pri_dur_hr": round(dur_hr, 2),
        "pri_dur_pct_p": round(dur_pct_p, 2),
        "period_verdict": period_verdict,
        "vsx_n_within_15as": len(vsx_close15),
        "vsx_matches_15as": vsx_close15,
        "simbad": sim_res,
        "plot_path": out_png,
    }
    with open(os.path.join(OUT_DIR, "gaia_4093079235917853184_vsx_summary.json"), "w") as fj:
        json.dump(summary, fj, indent=2)
    print(f"  [1.5] Saved VSX summary + plot to {out_png}", flush=True)
    return summary


# ==============================================================================
# PART 2: 2,000-STAR FRESH DETACHED EA SCAN IN NEWEST TESS SECTOR (95,94,93,90)
# ==============================================================================
def fetch_known_exofop_tics():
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
                known_tics.update(set(pd.to_numeric(df[tic_col], errors="coerce").dropna().astype(int)))
        except Exception:
            pass
    for prev_csv in [
        os.path.join(BASE_DIR, "raw_s91_s92_variable_hits.csv"),
        os.path.join(BASE_DIR, "round2", "round2_raw_ontarget_hits.csv"),
    ]:
        if os.path.exists(prev_csv):
            try:
                known_tics.update(set(pd.read_csv(prev_csv)["tic"].astype(int)))
            except Exception:
                pass
    return known_tics


def discover_newest_sector():
    for sec in [95, 94, 93, 90, 89]:
        url = f"https://archive.stsci.edu/missions/tess/download_scripts/sector/tesscurl_sector_{sec}_lc.sh"
        try:
            r = SESSION.get(url, timeout=25)
            if r.status_code == 200 and len(r.text) > 50000:
                matches = re.findall(r"(https://\S+tess\d+-s\d+-(\d+)-\d+-[a-z]_lc\.fits)", r.text)
                if len(matches) >= 2500:
                    print(f"  [2.0] Selected newest populated TESS Sector {sec} ({len(matches)} 2-min SPOC targets)!", flush=True)
                    return sec, {int(t_s): furl for furl, t_s in matches}
        except Exception:
            continue
    raise RuntimeError("Could not find a populated TESS sector among 95, 94, 93, 90, 89!")


def scan_one_ea(item):
    tic, url, sector = item
    try:
        r = requests.get(url, timeout=25)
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
    # STRICT detached EA filter: down_asym > 3.0 (kills spotted sinusoidal rotators!)
    if down_asym <= 3.0:
        return None

    b_ptp = 1.4826 * np.median(np.abs(np.diff(bf))) / np.sqrt(2.0)
    if b_ptp <= 0 or (dip_depth / b_ptp) < 12.0:
        return None

    # Count distinct deep eclipses (>= 2 dips separated by > 0.20 d)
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

    # SAP confirmation & strict mom_dr_sig < 4.0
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

    if np.isfinite(mom_dr_sig) and mom_dr_sig >= 4.0 and dr > 0.012:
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


def check_tpf_offset(tic, sector, ra_host, dec_host, p_final, t0_final, tp_map):
    """Download TPF if available and compute Out-minus-In eclipse difference image sky offset (arcsec)."""
    if tic not in tp_map:
        return np.nan
    try:
        r = requests.get(tp_map[tic], timeout=60)
        if r.status_code != 200:
            return np.nan
        with fits.open(BytesIO(r.content)) as htpf:
            d = htpf[1].data
            t = np.array(d["TIME"], dtype=float)
            fc = np.array(d["FLUX"], dtype=float)
            q = np.array(d["QUALITY"], dtype=int)
            wcs = WCS(htpf[2].header)
        g = np.isfinite(t) & (q == 0) & np.all(np.isfinite(fc), axis=(1, 2))
        t, fc = t[g], fc[g]
        ph_c = ((t - t0_final + 0.5 * p_final) % p_final) / p_final - 0.5
        in_e = np.abs(ph_c) < 0.03
        out_e = (np.abs(ph_c) > 0.12) & (np.abs(ph_c) < 0.38)
        if np.sum(in_e) < 10 or np.sum(out_e) < 50:
            return np.nan
        diff = np.nanmedian(fc[out_e], axis=0) - np.nanmedian(fc[in_e], axis=0)
        pr, pc = np.unravel_index(np.nanargmax(diff), diff.shape)
        r0, r1 = max(0, pr - 1), min(diff.shape[0], pr + 2)
        c0, c1 = max(0, pc - 1), min(diff.shape[1], pc + 2)
        sub = np.clip(diff[r0:r1, c0:c1], 0, None)
        rr, cc = np.mgrid[r0:r1, c0:c1]
        cr = float(np.sum(rr * sub) / np.sum(sub))
        cc_ = float(np.sum(cc * sub) / np.sum(sub))
        sc = wcs.pixel_to_world(cc_, cr)
        sep = float(np.hypot((sc.ra.deg - ra_host) * np.cos(np.deg2rad(dec_host)), sc.dec.deg - dec_host) * 3600.0)
        return round(sep, 2)
    except Exception:
        return np.nan


def refine_and_plot_ea(row, tp_map):
    tic = int(row["tic"])
    r = requests.get(row["url_lc"], timeout=30)
    r.raise_for_status()
    with fits.open(BytesIO(r.content)) as hdul:
        d = hdul[1].data
        t = np.array(d["TIME"], dtype=float)
        f = np.array(d["PDCSAP_FLUX"], dtype=float)
        q = np.array(d["QUALITY"], dtype=int)
    m = np.isfinite(t) & np.isfinite(f) & (q == 0) & (f > 0)
    t, f = t[m], f[m] / np.percentile(f[m], 75)

    # Bin to 10 min for BLS
    bins = np.arange(t.min(), t.max(), 0.007)
    ib = np.digitize(t, bins)
    cnt = np.bincount(ib)
    vb = cnt >= 2
    bt = np.bincount(ib, weights=t)[vb] / cnt[vb]
    bf = np.bincount(ib, weights=f)[vb] / cnt[vb]
    span = float(t.max() - t.min())

    bls = BoxLeastSquares(bt, bf)
    res = bls.autopower(np.array([0.04, 0.08, 0.14, 0.22, 0.35]), minimum_period=0.25, maximum_period=min(13.0, span * 0.48), frequency_factor=2.0)
    p_bls = float(res.period[int(np.argmax(res.power))])
    p_ls = float(row["ls_period_d"])

    # Only test fundamental BLS/LS periods and 2x (NOT 4x harmonic traps!)
    cands = [p_bls, p_ls]
    if 2.0 * p_bls <= span * 0.50:
        cands.append(2.0 * p_bls)
    if 2.0 * p_ls <= span * 0.50:
        cands.append(2.0 * p_ls)
    valid_p = []
    for p in cands:
        if 0.20 <= p <= span * 0.50 and not any(abs(p - vp) / vp < 0.015 for vp in valid_p):
            valid_p.append(p)

    # Pick lowest dispersion among fundamental candidates
    scored = sorted([(p, phase_dispersion(bt, bf, p, nbins=100)) for p in valid_p], key=lambda x: x[1])
    best_p, best_disp = scored[0]

    # Fine-grid refinement
    grid = np.linspace(best_p * 0.985, best_p * 1.015, 600)
    p_ref = float(grid[int(np.argmin([phase_dispersion(bt, bf, pt, nbins=100) for pt in grid]))])

    # Epoch & linear O-C fit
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
            dip = np.clip(1.0 - sf, 0, None)
            if np.max(dip) > 0.01:
                tc = float(np.sum(st * dip**2) / np.sum(dip**2))
                if abs(tc - tp) < wh * 0.65:
                    en.append(n)
                    tc_list.append(tc)

    p_err = np.nan
    if len(en) >= 3:
        en_a, tc_a = np.array(en, float), np.array(tc_list, float)
        c, cov = np.polyfit(en_a, tc_a, 1, cov=True)
        p_final, t0_final, p_err = float(c[0]), float(c[1]), float(np.sqrt(cov[0, 0]))
    else:
        p_final, t0_final = p_ref, t0_init

    # Measure depths, secondary phase, duration, OOT flatness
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
    # Strict detached EA check: flat OOT (oot_ratio < 0.30)
    if oot_ratio >= 0.30:
        return None

    is_ecc = (sec_depth >= 0.004) and (abs(sec_phase - 0.5) > 0.025)
    vsx_type = "EA (eccentric)" if is_ecc else "EA"

    # Inline TPF difference-image on-target check!
    tpf_off = check_tpf_offset(tic, int(row["sector"]), float(row["ra"]), float(row["dec"]), p_final, t0_final, tp_map)

    # Render VSX-ready 3-panel PNG
    out_png = os.path.join(PLOT_DIR, f"tic_{tic}_s{int(row['sector'])}_vsx_ea.png")
    fig = plt.figure(figsize=(12, 7.0))
    gs = fig.add_gridspec(2, 2, height_ratios=[1.0, 1.15], hspace=0.35, wspace=0.25)
    ax_f = fig.add_subplot(gs[0, :])
    ax_p = fig.add_subplot(gs[1, 0])
    ax_z = fig.add_subplot(gs[1, 1])

    ax_f.scatter(t, f_norm, s=0.9, c="black", alpha=0.4, rasterized=True)
    ax_f.set_xlabel("Time (BTJD = BJD_TDB - 2457000)")
    ax_f.set_ylabel("Norm. TESS Flux")
    ax_f.set_title(
        f"TIC {tic} ({row['simbad_id']}) [0 VSX] | {vsx_type} | S{int(row['sector'])} Tmag={row['tmag']:.2f}, CROWDSAP={row['crowdsap']:.3f} | P={p_final:.6f}d, BJD0={t0_final+2457000:.5f}",
        fontsize=9.5, fontweight="bold",
    )

    ax_p.scatter(ph, f_norm, s=1.2, c="steelblue", alpha=0.3, rasterized=True)
    ax_p.plot(bc[v], b_norm[v], c="crimson", lw=1.6)
    ax_p.set_xlim(0, 1)
    ax_p.set_xlabel(f"Orbital Phase (P = {p_final:.6f} d)")
    ax_p.set_ylabel("Norm. TESS Flux")
    ax_p.set_title(f"Phase Curve | Pri={pri_depth*100:.2f}%, Sec={sec_depth*100:.2f}% @ ph={sec_phase:.3f}", fontsize=9)

    half_hr = min(max((pri_dur_hr if np.isfinite(pri_dur_hr) else 4.0) * 1.6, 3.0), p_final * 12.0 * 0.45)
    mp = np.abs(ph_c * p_final * 24.0) <= half_hr
    ax_z.scatter(ph_c[mp] * p_final * 24.0, f_norm[mp], s=3, c="navy", alpha=0.5, label="Primary (0.0)", rasterized=True)
    phs = ((ph - sec_phase + 0.5) % 1.0) - 0.5
    ms = np.abs(phs * p_final * 24.0) <= half_hr
    ax_z.scatter(phs[ms] * p_final * 24.0, f_norm[ms], s=3, c="crimson", alpha=0.45, label=f"Secondary ({sec_phase:.3f})", rasterized=True)
    ax_z.set_xlim(-half_hr, half_hr)
    ax_z.set_xlabel("Hours from Eclipse Center")
    ax_z.set_ylabel("Norm. TESS Flux")
    ax_z.set_title(f"Eclipse Zoom | Dur~{pri_dur_hr:.2f}h ({pri_dur_ph*100:.1f}%P) | mom_sig={row['mom_dr_sig']} | TPF_off={tpf_off}\"", fontsize=8.5)
    ax_z.legend(fontsize=8, loc="lower right")

    plt.savefig(out_png, dpi=140, bbox_inches="tight")
    plt.close(fig)

    return {
        "tic": tic,
        "sector": int(row["sector"]),
        "simbad_id": row["simbad_id"],
        "simbad_otype": row["simbad_otype"],
        "ra_deg": round(float(row["ra"]), 6),
        "dec_deg": round(float(row["dec"]), 6),
        "tmag": round(float(row["tmag"]), 3),
        "crowdsap": row["crowdsap"],
        "sap_ratio": row["sap_ratio"],
        "mom_dr_sig": row["mom_dr_sig"],
        "tpf_offset_arcsec": tpf_off,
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


def main():
    t0 = time.time()

    # PART 1: Finish Gaia DR3 4093079235917853184
    try:
        run_part1_gaia_neb()
    except Exception as e:
        print(f"  PART 1 ERROR: {e}", flush=True)

    # PART 2: 2,000-star fresh detached EA scan in newest populated TESS sector
    print("\n" + "=" * 74, flush=True)
    print("[PART 2] 2,000-star fresh detached EA scan (CROWDSAP>=0.85, down_asym>3.0, 0-VSX)", flush=True)
    print("=" * 74, flush=True)

    known_tics = fetch_known_exofop_tics()
    sector, sec_map = discover_newest_sector()
    fresh_pool = [(tic, url, sector) for tic, url in sec_map.items() if tic not in known_tics]
    rng = np.random.default_rng(2026095)
    idx = rng.choice(len(fresh_pool), size=min(2000, len(fresh_pool)), replace=False)
    targets = [fresh_pool[i] for i in idx]
    print(f"  [2.1] Scanning {len(targets)} fresh Sector {sector} targets with 20 threads...", flush=True)

    t_s = time.time()
    hits = []
    done = 0
    with ThreadPoolExecutor(max_workers=20) as ex:
        futs = [ex.submit(scan_one_ea, item) for item in targets]
        for fut in as_completed(futs):
            done += 1
            res = fut.result()
            if res is not None:
                hits.append(res)
            if done % 250 == 0 or done == len(targets):
                print(f"        ...scanned {done}/{len(targets)} ({time.time()-t_s:.1f}s), {len(hits)} strict EA hits", flush=True)

    print(f"  [2.2] Scan done in {time.time()-t_s:.1f}s: {len(hits)} strict detached EA hits.", flush=True)
    if not hits:
        print("  No strict detached EA hits found in Part 2.", flush=True)
        return

    df_hits = pd.DataFrame(hits).sort_values("dip_depth_pct", ascending=False).reset_index(drop=True)
    df_hits.to_csv(os.path.join(OUT_DIR, "round3_raw_ea_hits.csv"), index=False)

    # Inline Harvard SIMBAD + AAVSO VSX API (keep ONLY 0-record uncatalogued EAs within 15"!)
    print(f"  [2.3] Cross-matching {len(df_hits)} EA hits against Harvard SIMBAD & AAVSO VSX API...", flush=True)
    def _chk(rd):
        ra, dec = float(rd["ra"]), float(rd["dec"])
        sim = query_simbad(ra, dec, radius_arcsec=15.0)
        rd.update(sim)
        if sim.get("simbad_known_var") is True:
            rd["cat_status"] = "SIMBAD_KNOWN"
            rd["vsx_n_15as"] = -1
            return rd
        vsx = query_vsx_api(ra, dec, radius_deg=0.015)
        if vsx is None:
            rd["cat_status"] = "VSX_ERR"
            rd["vsx_n_15as"] = -1
            return rd
        close = [v for v in vsx if v["sep_arcsec"] <= 15.0]
        rd["vsx_n_15as"] = len(close)
        rd["cat_status"] = "UNCATALOGUED_0_VSX" if len(close) == 0 else f"IN_VSX:{close[0]['name']}({close[0]['type']})"
        return rd

    checked = []
    with ThreadPoolExecutor(max_workers=10) as ex:
        for fut in as_completed([ex.submit(_chk, r.to_dict()) for _, r in df_hits.iterrows()]):
            checked.append(fut.result())

    df_chk = pd.DataFrame(checked).sort_values("dip_depth_pct", ascending=False).reset_index(drop=True)
    df_chk.to_csv(os.path.join(OUT_DIR, "round3_crossmatched_eas.csv"), index=False)
    print("        Catalog breakdown:", df_chk["cat_status"].value_counts().head(10).to_dict(), flush=True)

    uncat = df_chk[df_chk["cat_status"] == "UNCATALOGUED_0_VSX"].head(12).reset_index(drop=True)
    print(f"  [2.4] Refining, TPF-checking, and plotting {len(uncat)} truly uncatalogued (0-VSX) detached EAs...", flush=True)

    # Fetch Sector TPF index once for inline TPF offset check
    tp_map = {}
    if len(uncat) > 0:
        try:
            r_tp = SESSION.get(f"https://archive.stsci.edu/missions/tess/download_scripts/sector/tesscurl_sector_{sector}_tp.sh", timeout=25)
            if r_tp.status_code == 200:
                tp_map = {int(ts): u for u, ts in re.findall(r"(https://\S+tess\d+-s\d+-(\d+)-\d+-[a-z]_tp\.fits)", r_tp.text)}
        except Exception:
            pass

    final_rows = []
    for idx_u, row in uncat.iterrows():
        print(f"        [{idx_u+1}/{len(uncat)}] TIC {int(row['tic'])} ({row['simbad_id']}, T={row['tmag']:.2f}, depth={row['dip_depth_pct']}%)...", flush=True)
        try:
            res = refine_and_plot_ea(row, tp_map)
            if res is not None:
                final_rows.append(res)
                print(
                    f"            -> {res['vsx_type']} | P={res['period_d']:.6f}d | Pri={res['pri_depth_pct']:.2f}%, "
                    f"Sec={res['sec_depth_pct']:.2f}% @ {res['sec_phase']:.3f} | TPF_off={res['tpf_offset_arcsec']}\"",
                    flush=True,
                )
            else:
                print("            -> Filtered out (OOT not flat enough for detached EA).", flush=True)
        except Exception as e:
            print(f"            -> Error: {e}", flush=True)

    df_final = pd.DataFrame(final_rows)
    out_csv = os.path.join(OUT_DIR, "round3_uncatalogued_eas.csv")
    df_final.to_csv(out_csv, index=False)
    print(f"\n[DONE] Total elapsed: {time.time()-t0:.1f}s. Saved {len(df_final)} uncatalogued EAs to {out_csv}", flush=True)


if __name__ == "__main__":
    main()
