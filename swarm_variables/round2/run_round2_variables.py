#!/usr/bin/env python3
"""
Round 2 Variable Star & Eclipsing Binary Pipeline:
  Part 1: TPF Difference-Image Localization of the confirmed uncatalogued NEB near TIC 196907008 (HD 170251)
  Part 2: 2,000-star FRESH S91+S92 non-TOI/cTOI scan with built-in CROWDSAP>0.7, mom_dr_sig<5,
          S91/S92 depth consistency <=30%, Harvard SIMBAD, AAVSO VSX API, ESA Gaia DR3, and VSX-ready PNGs.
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
OUT_DIR = os.path.join(BASE_DIR, "round2")
PLOT_DIR = os.path.join(OUT_DIR, "plots")
os.makedirs(PLOT_DIR, exist_ok=True)

SESSION = requests.Session()
SESSION.headers.update({"User-Agent": "AstroHunter-VariableStars-R2/1.0"})

SKIP_TICS = {419729543}

VAR_OTYPE_TOKENS = {
    "EB*", "Al*", "bL*", "WU*", "V*", "RR*", "DSCT", "dS*", "gD*", "bC*", "Cep", "cC*",
    "BY*", "RS*", "Ell", "El*", "Pu*", "Ro*", "LP*", "Mira", "Mi*", "CV*", "NL*", "DN*",
    "No*", "SX*", "ACV", "a2*", "Fl*", "Er*", "Ir*", "Pe*", "RC*", "RV*", "SR*", "WV*",
    "TT*", "Or*", "Y*O", "SB*", "HMX", "LMX", "XB*", "RotV", "Var", "Ecl", "Puls",
    "RRLyr", "BYDra", "RSCVn", "delSct", "gamDor", "EB", "V*?", "EB*?",
}

EB_VSX_TYPES = {"EA", "EB", "EW", "E", "ED", "EC", "ESD", "EP"}
MISCLASS_VSX_TYPES = {"MISC", "VAR", "L", "S", "CST", "UV", "YSO", "ROT", "BY", "RS", "SR", "NSV"}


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
        pass
    return {"simbad_found": None, "simbad_known_var": None, "simbad_id": "ERR", "simbad_otype": "", "simbad_sep": np.nan}


def query_vsx_api(ra, dec, radius_deg=0.015):
    """Query AAVSO VSX JSON API directly and compute exact angular separations."""
    url = "https://www.aavso.org/vsx/index.php"
    params = {
        "view": "api.list",
        "ra": f"{ra:.6f}",
        "dec": f"{dec:.6f}",
        "radius": f"{radius_deg:.5f}",
        "format": "json",
    }
    try:
        r = requests.get(url, params=params, timeout=20, headers={"User-Agent": "AstroHunter-R2/1.0"})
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


def classify_vsx_match(vsx_list, measured_period):
    """Return ('UNCATALOGUED', ''), ('VSX_REVISION', desc), or ('ALREADY_IN_VSX', desc)."""
    if vsx_list is None:
        return "VSX_ERR", ""
    close = [v for v in vsx_list if v["sep_arcsec"] <= 15.0]
    if not close:
        return "UNCATALOGUED", ""
    v = close[0]
    vtype_raw = v["type"].upper()
    vtypes = set(re.split(r"[/+|:]", vtype_raw))
    vper = _flt(v["period"]) if v["period"] else np.nan
    desc = f"{v['name']} (OID {v['oid']}, {v['type']}, P={v['period']}, sep={v['sep_arcsec']}\")"

    # Check if already catalogued as EB with matching period (within 5% of P, 2P, or 0.5P)
    period_matches = False
    if np.isfinite(vper) and vper > 0 and np.isfinite(measured_period) and measured_period > 0:
        for mult in (0.5, 1.0, 2.0):
            if abs(vper - measured_period * mult) / (measured_period * mult) < 0.05:
                period_matches = True
                break

    if (vtypes & EB_VSX_TYPES) and period_matches:
        return "ALREADY_IN_VSX", desc
    if (vtypes & MISCLASS_VSX_TYPES) or not period_matches:
        # Badly misclassified or wrong/missing period -> great VSX revision candidate!
        if (vtypes & MISCLASS_VSX_TYPES) or (not np.isfinite(vper)) or (not period_matches):
            return "VSX_REVISION", desc
    return "ALREADY_IN_VSX", desc


def query_gaia_esa(ra, dec, radius_arcsec=60.0, g_max=19.0):
    r_deg = radius_arcsec / 3600.0
    adql = f"""
    SELECT TOP 40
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
            timeout=30,
        )
        if r.status_code == 200 and r.text.strip():
            return pd.read_csv(StringIO(r.text))
    except Exception:
        pass
    return pd.DataFrame()


# ==============================================================================
# PART 1: TPF LOCALIZATION OF UNCATALOGUED NEB NEAR TIC 196907008 (HD 170251)
# ==============================================================================
def run_part1_tpf_localization():
    print("=" * 72, flush=True)
    print("[PART 1] Localizing uncatalogued NEB near TIC 196907008 (HD 170251)", flush=True)
    print("=" * 72, flush=True)

    tic = 196907008
    ra_host, dec_host = 277.483001, -33.481265

    # Find Sector 92 TPF URL from archive.stsci.edu
    print("  [1.1] Fetching Sector 92 TPF index for TIC 196907008...", flush=True)
    tp_idx_url = "https://archive.stsci.edu/missions/tess/download_scripts/sector/tesscurl_sector_92_tp.sh"
    r_idx = SESSION.get(tp_idx_url, timeout=30)
    r_idx.raise_for_status()
    m = re.search(rf"(https://\S+tess\d+-s0092-0*{tic}-\d+-[a-z]_tp\.fits)", r_idx.text)
    if not m:
        print("  ERROR: TIC 196907008 not found in tesscurl_sector_92_tp.sh!", flush=True)
        return None
    tpf_url = m.group(1)
    print(f"  [1.2] Downloading S92 TPF: {tpf_url}", flush=True)
    r_tpf = SESSION.get(tpf_url, timeout=90)
    r_tpf.raise_for_status()

    # Also grab S92 LC for exact eclipse phasing
    lc_url = "https://mast.stsci.edu/api/v0.1/Download/file/?uri=mast:TESS/product/tess2025127075000-s0092-0000000196907008-0289-s_lc.fits"
    r_lc = SESSION.get(lc_url, timeout=30)
    r_lc.raise_for_status()
    with fits.open(BytesIO(r_lc.content)) as hlc:
        d = hlc[1].data
        tl = np.array(d["TIME"], dtype=float)
        fl = np.array(d["PDCSAP_FLUX"], dtype=float)
        ql = np.array(d["QUALITY"], dtype=int)
    ml = np.isfinite(tl) & np.isfinite(fl) & (ql == 0)
    tl, fl = tl[ml], fl[ml] / np.nanmedian(fl[ml])

    # Find exact T0 in S92 for P = 0.872523 d
    p_init = 0.872523
    ph_test = (tl % p_init) / p_init
    nb = 100
    bmed = [np.median(fl[(ph_test >= i / nb) & (ph_test < (i + 1) / nb)]) for i in range(nb)]
    ph_min = (int(np.argmin(bmed)) + 0.5) / nb
    k0 = int(np.floor(tl.min() / p_init))
    t0_s92 = (k0 + ph_min) * p_init
    if t0_s92 < tl.min():
        t0_s92 += p_init

    # Open TPF
    with fits.open(BytesIO(r_tpf.content)) as htpf:
        d = htpf[1].data
        t_tp = np.array(d["TIME"], dtype=float)
        flux_cube = np.array(d["FLUX"], dtype=float)  # (N_t, nrow, ncol)
        q_tp = np.array(d["QUALITY"], dtype=int)
        ap_mask = np.array(htpf[2].data, dtype=int)
        wcs = WCS(htpf[2].header)

    good = np.isfinite(t_tp) & (q_tp == 0) & np.all(np.isfinite(flux_cube), axis=(1, 2))
    t_tp = t_tp[good]
    flux_cube = flux_cube[good]
    nrow, ncol = flux_cube.shape[1], flux_cube.shape[2]
    print(f"  [1.3] TPF loaded: {len(t_tp)} cadences, shape={nrow}x{ncol} px", flush=True)

    # In-eclipse vs Out-of-eclipse mask at P = 0.872523 d
    ph_c = ((t_tp - t0_s92 + 0.5 * p_init) % p_init) / p_init - 0.5
    in_ecl = np.abs(ph_c) < 0.045
    out_ecl = (np.abs(ph_c) > 0.12) & (np.abs(ph_c) < 0.38)
    print(f"        In-eclipse cadences: {np.sum(in_ecl)}, Out-of-eclipse cadences: {np.sum(out_ecl)}", flush=True)

    mean_img = np.nanmedian(flux_cube[out_ecl], axis=0)
    in_img = np.nanmedian(flux_cube[in_ecl], axis=0)
    diff_img = mean_img - in_img  # Positive = flux drop during eclipse!

    # Find peak pixel of diff_img
    peak_r, peak_c = np.unravel_index(np.nanargmax(diff_img), diff_img.shape)
    # Flux-weighted centroid in 3x3 box around peak pixel
    r0, r1 = max(0, peak_r - 1), min(nrow, peak_r + 2)
    c0, c1 = max(0, peak_c - 1), min(ncol, peak_c + 2)
    sub_diff = np.clip(diff_img[r0:r1, c0:c1], 0, None)
    rr, cc = np.mgrid[r0:r1, c0:c1]
    cent_r = float(np.sum(rr * sub_diff) / np.sum(sub_diff))
    cent_c = float(np.sum(cc * sub_diff) / np.sum(sub_diff))
    sky_coord = wcs.pixel_to_world(cent_c, cent_r)
    ra_neb, dec_neb = float(sky_coord.ra.deg), float(sky_coord.dec.deg)
    sep_from_host = float(np.hypot((ra_neb - ra_host) * np.cos(np.deg2rad(dec_host)), dec_neb - dec_host) * 3600.0)
    print(f"  [1.4] Difference-image peak pixel: (row={peak_r}, col={peak_c}), centroid=({cent_r:.2f}, {cent_c:.2f})", flush=True)
    print(f"        WCS Sky Position: RA={ra_neb:.6f}, Dec={dec_neb:.6f} ({sep_from_host:.1f}\" from TIC 196907008)", flush=True)

    # Query ESA Gaia DR3 around both TIC 196907008 and the NEB centroid
    print("  [1.5] Querying ESA Gaia DR3 stars across the TPF field...", flush=True)
    gaia_df = query_gaia_esa(ra_neb, dec_neb, radius_arcsec=80.0, g_max=18.5)
    gaia_host_df = query_gaia_esa(ra_host, dec_host, radius_arcsec=100.0, g_max=16.5)
    gaia_all = pd.concat([gaia_df, gaia_host_df]).drop_duplicates(subset=["source_id"]).reset_index(drop=True)
    if len(gaia_all) > 0:
        px_c, px_r = wcs.all_world2pix(gaia_all["ra"].values, gaia_all["dec"].values, 0)
        gaia_all["col"] = px_c
        gaia_all["row"] = px_r
        gaia_all["dist_to_peak_px"] = np.hypot(px_c - cent_c, px_r - cent_r)
        gaia_all["sep_to_peak_as"] = np.hypot(
            (gaia_all["ra"] - ra_neb) * np.cos(np.deg2rad(dec_neb)),
            gaia_all["dec"] - dec_neb,
        ) * 3600.0
        gaia_all = gaia_all.sort_values("sep_to_peak_as").reset_index(drop=True)

    # Extract custom 2x2 aperture light curve centered on peak pixel (to isolate NEB from bright HD 170251)
    # Use single peak pixel (best isolation from T=8.4 HD 170251!)
    f_pix = flux_cube[:, peak_r, peak_c]
    # Also check background median from faintest 20% pixels
    bkg_med = np.percentile(flux_cube, 15, axis=(1, 2))
    f_pix_sub = f_pix - bkg_med
    f_pix_norm = f_pix_sub / np.nanpercentile(f_pix_sub, 85)

    # Test P vs 2*P on peak pixel LC (check odd vs even eclipse depths!)
    p1 = p_init
    p2 = 2.0 * p_init
    ph2 = ((t_tp - t0_s92 + 0.5 * p2) % p2) / p2 - 0.5
    d_odd = float(1.0 - np.nanmedian(f_pix_norm[np.abs(ph2) < 0.02]))
    ph2_sec = ((t_tp - t0_s92) % p2) / p2
    d_even = float(1.0 - np.nanmedian(f_pix_norm[np.abs(ph2_sec - 0.5) < 0.02]))
    # Also check if there's a secondary eclipse at phase 0.5 of p1 (0.872523d)
    ph1 = ((t_tp - t0_s92) % p1) / p1
    d_p1_sec = float(1.0 - np.nanmedian(f_pix_norm[np.abs(ph1 - 0.5) < 0.03]))

    # Choose P = 2*p1 if odd & even depths differ significantly (>15% rel), else check if secondary exists at p1
    if abs(d_odd - d_even) / max(d_odd, d_even, 1e-4) > 0.15:
        p_neb = p2
        pri_depth_pix = max(d_odd, d_even)
        sec_depth_pix = min(d_odd, d_even)
    else:
        p_neb = p1
        pri_depth_pix = float(1.0 - np.nanmedian(f_pix_norm[np.abs(ph_c) < 0.02]))
        sec_depth_pix = max(0.0, d_p1_sec)

    # Check top 5 closest Gaia DR3 stars to the difference-image centroid against VSX & SIMBAD
    cand_gaia = []
    if len(gaia_all) > 0:
        for _, gr in gaia_all.head(5).iterrows():
            gra, gdec = float(gr["ra"]), float(gr["dec"])
            vsx_g = query_vsx_api(gra, gdec, radius_deg=0.008)
            vsx_close = [v for v in (vsx_g or []) if v["sep_arcsec"] <= 15.0]
            sim_g = query_simbad(gra, gdec, radius_arcsec=10.0)
            cand_gaia.append({
                "gaia_source_id": str(int(gr["source_id"])),
                "ra": round(gra, 6),
                "dec": round(gdec, 6),
                "gmag": round(float(gr["phot_g_mean_mag"]), 3),
                "bp_rp": round(float(gr["bp_rp"]), 3) if pd.notna(gr["bp_rp"]) else np.nan,
                "ruwe": round(float(gr["ruwe"]), 3) if pd.notna(gr["ruwe"]) else np.nan,
                "sep_to_peak_as": round(float(gr["sep_to_peak_as"]), 2),
                "dist_to_peak_px": round(float(gr["dist_to_peak_px"]), 2),
                "vsx_n_15as": len(vsx_close),
                "vsx_match": str(vsx_close[0]) if vsx_close else "",
                "simbad_id": sim_g.get("simbad_id", ""),
                "simbad_otype": sim_g.get("simbad_otype", ""),
            })
            print(
                f"        Gaia DR3 {int(gr['source_id'])}: G={gr['phot_g_mean_mag']:.2f}, sep={gr['sep_to_peak_as']:.1f}\" "
                f"({gr['dist_to_peak_px']:.2f} px), VSX(<15\")={len(vsx_close)}, SIMBAD={sim_g.get('simbad_id','')} ({sim_g.get('simbad_otype','')})",
                flush=True,
            )

    # Plot 3-panel TPF Localization Figure
    fig, axes = plt.subplots(1, 3, figsize=(15.5, 4.8))
    ax0, ax1, ax2 = axes

    im0 = ax0.imshow(np.log10(np.clip(mean_img, 1, None)), origin="lower", cmap="viridis")
    ax0.set_title("S92 Out-of-Eclipse TPF (log10 e-/s)", fontsize=10)
    plt.colorbar(im0, ax=ax0, fraction=0.046)

    im1 = ax1.imshow(diff_img, origin="lower", cmap="magma")
    ax1.set_title(f"Difference Image (Out - In Eclipse)\nPeak ({cent_c:.2f}, {cent_r:.2f}), {sep_from_host:.1f}\" from HD 170251", fontsize=9.5)
    plt.colorbar(im1, ax=ax1, fraction=0.046)

    # Overlay SPOC aperture outline + Gaia stars on both ax0 and ax1
    ap_sel = (ap_mask & 2) > 0
    for ax in (ax0, ax1):
        for r_i in range(nrow):
            for c_i in range(ncol):
                if ap_sel[r_i, c_i]:
                    ax.add_patch(plt.Rectangle((c_i - 0.5, r_i - 0.5), 1, 1, fill=False, ec="cyan", lw=1.0, alpha=0.8))
        if len(gaia_all) > 0:
            in_fov = (gaia_all["col"] >= -0.5) & (gaia_all["col"] <= ncol - 0.5) & (gaia_all["row"] >= -0.5) & (gaia_all["row"] <= nrow - 0.5)
            gv = gaia_all[in_fov]
            sizes = np.clip((18.0 - gv["phot_g_mean_mag"]) * 14.0, 12, 160)
            ax.scatter(gv["col"], gv["row"], s=sizes, facecolors="none", edgecolors="lime", lw=1.2)
            # Label top 3 closest to peak
            for idx_g, gr in gv.head(3).iterrows():
                ax.text(gr["col"] + 0.25, gr["row"] + 0.25, f"G={gr['phot_g_mean_mag']:.1f}", color="white", fontsize=7.5, fontweight="bold")
        ax.scatter([cent_c], [cent_r], marker="+", s=160, c="red", lw=2.0, label="Eclipse centroid")
        ax.set_xlabel("TPF Column (px)")
        ax.set_ylabel("TPF Row (px)")

    # Panel 3: Peak-pixel light curve phase-folded at p_neb
    ph_plot = ((t_tp - t0_s92) % p_neb) / p_neb
    ax2.scatter(ph_plot, f_pix_norm, s=1.5, c="navy", alpha=0.35, rasterized=True)
    edges = np.linspace(0, 1, 101)
    bc = 0.5 * (edges[:-1] + edges[1:])
    bm = [np.nanmedian(f_pix_norm[(ph_plot >= edges[i]) & (ph_plot < edges[i + 1])]) for i in range(100)]
    ax2.plot(bc, bm, c="crimson", lw=1.8)
    ax2.set_xlim(0, 1)
    ax2.set_xlabel(f"Phase (P = {p_neb:.6f} d)")
    ax2.set_ylabel("Peak-Pixel Norm. Flux")
    ax2.set_title(f"Peak Pixel ({peak_r},{peak_c}) Phase Curve\nPri={pri_depth_pix*100:.1f}%, Sec={sec_depth_pix*100:.1f}% (odd={d_odd*100:.1f}%, even={d_even*100:.1f}%)", fontsize=9)

    plt.tight_layout()
    out_png = os.path.join(PLOT_DIR, "tic_196907008_neb_tpf_localization.png")
    plt.savefig(out_png, dpi=140, bbox_inches="tight")
    plt.close(fig)
    print(f"  [1.6] Saved TPF localization plot to {out_png}", flush=True)

    summary = {
        "target_tic": tic,
        "host_ra": ra_host,
        "host_dec": dec_host,
        "peak_pixel_row": int(peak_r),
        "peak_pixel_col": int(peak_c),
        "centroid_row": round(cent_r, 3),
        "centroid_col": round(cent_c, 3),
        "neb_ra_deg": round(ra_neb, 6),
        "neb_dec_deg": round(dec_neb, 6),
        "sep_from_tic_arcsec": round(sep_from_host, 2),
        "period_d": round(p_neb, 6),
        "epoch_btjd": round(t0_s92, 5),
        "epoch_bjd_tdb": round(t0_s92 + 2457000.0, 5),
        "peak_pix_pri_depth_pct": round(pri_depth_pix * 100.0, 2),
        "peak_pix_sec_depth_pct": round(sec_depth_pix * 100.0, 2),
        "odd_depth_pct": round(d_odd * 100.0, 2),
        "even_depth_pct": round(d_even * 100.0, 2),
        "closest_gaia_stars": cand_gaia,
        "plot_path": out_png,
    }
    with open(os.path.join(OUT_DIR, "tic_196907008_neb_localization.json"), "w") as fj:
        json.dump(summary, fj, indent=2)
    return summary


# ==============================================================================
# PART 2: 2,000-STAR FRESH S91+S92 VARIABLE STAR SCAN WITH VSX + ON-TARGET CUTS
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
    return known_tics


def fetch_sector_map(sector):
    url = f"https://archive.stsci.edu/missions/tess/download_scripts/sector/tesscurl_sector_{sector}_lc.sh"
    r = requests.get(url, timeout=30)
    r.raise_for_status()
    matches = re.findall(r"(https://\S+tess\d+-s\d+-(\d+)-\d+-[a-z]_lc\.fits)", r.text)
    return {int(tic_str): furl for furl, tic_str in matches}


def fetch_fresh_targets(known_tics, target_count=2000):
    print("\n" + "=" * 72, flush=True)
    print(f"[PART 2] Fetching {target_count} FRESH S91+S92 non-TOI/cTOI targets (skipping Round 1)", flush=True)
    print("=" * 72, flush=True)
    s91 = fetch_sector_map(91)
    s92 = fetch_sector_map(92)
    s91_clean = {tic: url for tic, url in s91.items() if tic not in known_tics}
    s92_clean = {tic: url for tic, url in s92.items() if tic not in known_tics}

    both_tics = sorted(set(s91_clean.keys()) & set(s92_clean.keys()))
    only_s92 = sorted(set(s92_clean.keys()) - set(s91_clean.keys()))
    only_s91 = sorted(set(s91_clean.keys()) - set(s92_clean.keys()))

    # Reproduce exact Round-1 1,500 TICs to skip them cleanly!
    rng_r1 = np.random.default_rng(2026091)
    r1_idx = rng_r1.choice(len(both_tics), size=min(1500, len(both_tics)), replace=False)
    r1_tics = {both_tics[i] for i in r1_idx}

    # Also skip any TIC in Round-1 raw hits CSV
    r1_csv = os.path.join(BASE_DIR, "raw_s91_s92_variable_hits.csv")
    if os.path.exists(r1_csv):
        r1_tics.update(set(pd.read_csv(r1_csv)["tic"].astype(int)))

    fresh_both = [tic for tic in both_tics if tic not in r1_tics]
    print(f"  Remaining FRESH BOTH S91&S92 targets: {len(fresh_both)} (skipped {len(r1_tics)} Round-1 TICs)", flush=True)

    targets = [(tic, s92_clean[tic], s91_clean[tic], True) for tic in fresh_both]
    rem = target_count - len(targets)
    if rem > 0:
        pool = [(tic, s92_clean[tic], None, False) for tic in only_s92 if tic not in r1_tics] + [
            (tic, s91_clean[tic], None, False) for tic in only_s91 if tic not in r1_tics
        ]
        rng_r2 = np.random.default_rng(2026092)
        idx = rng_r2.choice(len(pool), size=min(rem, len(pool)), replace=False)
        for i in idx:
            targets.append(pool[i])

    print(f"  Selected {len(targets)} FRESH targets ({sum(1 for x in targets if x[3])} multi-sector S91+S92).", flush=True)
    return targets


def scan_one_r2(item):
    tic, url_p, url_s, is_multi = item
    try:
        r = requests.get(url_p, timeout=25)
        if r.status_code != 200:
            return None
        with fits.open(BytesIO(r.content)) as hdul:
            hdr0 = hdul[0].header
            hdr1 = hdul[1].header
            crowdsap = _flt(hdr1.get("CROWDSAP"))
            if not np.isfinite(crowdsap) or crowdsap < 0.70:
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
            sector = int(hdr0.get("SECTOR", 0))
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
    if np.sum(sap_ok) > 1000:
        sap = sap / np.percentile(sap[sap_ok], 75)
    else:
        return None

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

    p01, p50, p99 = np.percentile(fc, [0.5, 50, 99.5])
    if (p99 - p01) < 0.012:
        return None

    ptp_sigma = 1.4826 * np.median(np.abs(np.diff(fc))) / np.sqrt(2.0)
    if ptp_sigma <= 0 or (p99 - p01) / ptp_sigma < 10.0:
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
    b_ptp = 1.4826 * np.median(np.abs(np.diff(bf))) / np.sqrt(2.0)
    if b_ptp <= 0:
        b_ptp = ptp_sigma / np.sqrt(5.0)
    down_asym = dip_depth / max(up_amp, 1e-4)

    # Count distinct deep dips
    dip_thresh = bp50 - max(0.010, 6.0 * b_ptp, 0.35 * dip_depth)
    in_dip_b = bf < dip_thresh
    n_dips = 0
    if np.any(in_dip_b):
        d_idx = np.where(in_dip_b)[0]
        splits = np.where(np.diff(bt[d_idx]) > 0.20)[0] + 1
        for g in np.split(d_idx, splits):
            if len(g) >= 2:
                n_dips += 1

    # Lomb-Scargle
    ls = LombScargle(bt, bf)
    freq, power = ls.autopower(minimum_frequency=1.0 / 14.0, maximum_frequency=1.0 / 0.08, samples_per_peak=5)
    best_i = int(np.argmax(power))
    ls_power = float(power[best_i])
    ls_period = float(1.0 / freq[best_i])

    # Classify strictly for EBs (EA / EB / EW) and striking periodic variables
    cand_class = None
    if n_dips >= 2 and dip_depth >= 0.015 and down_asym >= 2.2 and (dip_depth / b_ptp) >= 12.0:
        cand_class = "EA_CAND"
    elif ls_power >= 0.65 and dip_depth >= 0.025 and down_asym >= 1.35 and (dip_depth / b_ptp) >= 15.0:
        cand_class = "EB_EW_CAND"
    elif ls_power >= 0.80 and (bp99 - bp01) >= 0.06 and (bp99 - bp01) / b_ptp >= 20.0:
        cand_class = "PER_VAR_CAND"

    if cand_class is None:
        return None

    # Quick SAP & Centroid check on raw cadences (in-dip vs out-of-dip)
    in_dip_raw = fc < dip_thresh
    oot_raw = fc > np.percentile(fc, 65)
    if np.sum(in_dip_raw) < 15 or np.sum(oot_raw) < 200:
        return None

    pdc_d = float(np.median(fc[oot_raw]) - np.median(fc[in_dip_raw]))
    sap_d = float(np.nanmedian(sapc[oot_raw]) - np.nanmedian(sapc[in_dip_raw]))
    if not np.isfinite(sap_d) or pdc_d <= 0 or (sap_d / pdc_d) < 0.45:
        return None

    # Centroid shift significance mom_dr_sig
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
        err_x = np.sqrt(sx_in**2 / np.sum(m_in_c) + sx_out**2 / np.sum(m_out_c))
        err_y = np.sqrt(sy_in**2 / np.sum(m_in_c) + sy_out**2 / np.sum(m_out_c))
        err_r = max(float(np.hypot(err_x, err_y)), 1e-4)
        mom_dr_sig = dr / err_r
    else:
        dr, mom_dr_sig = np.nan, np.nan

    if np.isfinite(mom_dr_sig) and mom_dr_sig >= 5.0 and dr > 0.015:
        return None

    score = min(dip_depth * 100.0, 40.0) + (20.0 if cand_class == "EA_CAND" else 10.0) + (15.0 if is_multi else 0.0) + ls_power * 20.0

    return {
        "tic": tic,
        "sector_screened": sector,
        "is_multi_s91_s92": is_multi,
        "ra": ra,
        "dec": dec,
        "tmag": tmag,
        "teff": teff,
        "radius_rsun": rad,
        "crowdsap_p": round(crowdsap, 4),
        "cand_class": cand_class,
        "score": round(score, 2),
        "dip_depth_pct": round(dip_depth * 100.0, 3),
        "sap_ratio": round(sap_d / pdc_d, 3),
        "down_asym": round(down_asym, 2),
        "n_dips": n_dips,
        "ls_period_d": round(ls_period, 5),
        "ls_power": round(ls_power, 4),
        "mom_dr_px": round(dr, 4) if np.isfinite(dr) else np.nan,
        "mom_dr_sig": round(mom_dr_sig, 2) if np.isfinite(mom_dr_sig) else np.nan,
        "url_primary": url_p,
        "url_secondary": url_s or "",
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


def refine_and_plot_survivor(row):
    tic = int(row["tic"])
    # Load primary sector (and secondary if multi-sector)
    def _load(url):
        r = requests.get(url, timeout=30)
        r.raise_for_status()
        with fits.open(BytesIO(r.content)) as hdul:
            csap = _flt(hdul[1].header.get("CROWDSAP"))
            d = hdul[1].data
            t = np.array(d["TIME"], dtype=float)
            f = np.array(d["PDCSAP_FLUX"], dtype=float)
            sap = np.array(d["SAP_FLUX"], dtype=float)
            q = np.array(d["QUALITY"], dtype=int)
            cx = np.array(d["MOM_CENTR1"], dtype=float)
            cy = np.array(d["MOM_CENTR2"], dtype=float)
        m = np.isfinite(t) & np.isfinite(f) & (q == 0) & (f > 0)
        t, f, sap, cx, cy = t[m], f[m], sap[m], cx[m], cy[m]
        f = f / np.percentile(f, 75)
        sap = sap / np.nanpercentile(sap[np.isfinite(sap) & (sap > 0)], 75)
        cx = cx - np.nanmedian(cx)
        cy = cy - np.nanmedian(cy)
        return t, f, sap, cx, cy, csap

    t_p, f_p, s_p, cx_p, cy_p, csap_p = _load(row["url_primary"])
    csap_s = np.nan
    depth_consistency_ok = True
    d_s1, d_s2 = np.nan, np.nan

    if row["is_multi_s91_s92"] and row["url_secondary"]:
        t_s, f_s, s_s, cx_s, cy_s, csap_s = _load(row["url_secondary"])
        if not np.isfinite(csap_s) or csap_s < 0.70:
            return None
        d_s1 = float(1.0 - np.percentile(f_s, 0.5))
        d_s2 = float(1.0 - np.percentile(f_p, 0.5))
        if max(d_s1, d_s2) > 0 and abs(d_s1 - d_s2) / max(d_s1, d_s2) > 0.30:
            depth_consistency_ok = False
        t = np.concatenate([t_s, t_p])
        f = np.concatenate([f_s, f_p])
        sap = np.concatenate([s_s, s_p])
        cx = np.concatenate([cx_s, cx_p])
        cy = np.concatenate([cy_s, cy_p])
        o = np.argsort(t)
        t, f, sap, cx, cy = t[o], f[o], sap[o], cx[o], cy[o]
    else:
        t, f, sap, cx, cy = t_p, f_p, s_p, cx_p, cy_p

    if not depth_consistency_ok:
        return None

    # Bin to 10 min for period refinement
    bins = np.arange(t.min(), t.max(), 0.007)
    ib = np.digitize(t, bins)
    cnt = np.bincount(ib)
    vb = cnt >= 2
    bt = np.bincount(ib, weights=t)[vb] / cnt[vb]
    bf = np.bincount(ib, weights=f)[vb] / cnt[vb]
    span = float(t.max() - t.min())

    ls = LombScargle(bt, bf)
    freq, power = ls.autopower(minimum_frequency=1.0 / min(26.0, span * 0.55), maximum_frequency=1.0 / 0.08, samples_per_peak=10)
    p_ls = float(1.0 / freq[np.argmax(power)])
    cands = [p_ls, 2.0 * p_ls, 0.5 * p_ls, float(row["ls_period_d"]), 2.0 * float(row["ls_period_d"])]

    if row["cand_class"] in ("EA_CAND", "EB_EW_CAND"):
        try:
            bls = BoxLeastSquares(bt, bf)
            res = bls.autopower(np.array([0.04, 0.08, 0.14, 0.22, 0.35]), minimum_period=0.25, maximum_period=min(24.0, span * 0.48), frequency_factor=2.0)
            p_bls = float(res.period[int(np.argmax(res.power))])
            cands.extend([p_bls, 2.0 * p_bls, 0.5 * p_bls])
        except Exception:
            pass

    valid_p = []
    for p in cands:
        if 0.08 <= p <= span * 0.55 and not any(abs(p - vp) / vp < 0.01 for vp in valid_p):
            valid_p.append(p)

    scored = sorted([(p, phase_dispersion(bt, bf, p, nbins=100)) for p in valid_p], key=lambda x: x[1])
    best_p, best_disp = scored[0]

    # Check 2*best_p for odd/even primary-secondary asymmetry
    p2 = 2.0 * best_p
    if p2 <= span * 0.55:
        disp2 = phase_dispersion(bt, bf, p2, nbins=100)
        ph2 = (bt % p2) / p2
        nb = 100
        bm2 = np.array([np.median(bf[(ph2 >= i / nb) & (ph2 < (i + 1) / nb)]) if np.any((ph2 >= i / nb) & (ph2 < (i + 1) / nb)) else 1.0 for i in range(nb)])
        i_min = int(np.argmin(bm2))
        d_pri = 1.0 - bm2[i_min]
        i_sec = (i_min + nb // 2) % nb
        d_sec = 1.0 - min(bm2[(i_sec + k) % nb] for k in range(-3, 4))
        if (disp2 < best_disp * 0.96) or (d_pri > 0.01 and abs(d_pri - d_sec) / max(d_pri, 1e-4) > 0.12 and disp2 < best_disp * 1.15):
            best_p = p2

    # Fine-grid refinement
    grid = np.linspace(best_p * 0.985, best_p * 1.015, 600)
    p_ref = float(grid[int(np.argmin([phase_dispersion(bt, bf, pt, nbins=100) for pt in grid]))])
    grid2 = np.linspace(p_ref * 0.998, p_ref * 1.002, 400)
    p_ref = float(grid2[int(np.argmin([phase_dispersion(bt, bf, pt, nbins=120) for pt in grid2]))])

    # Epoch T0 & linear O-C fit across eclipses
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
    wh = min(0.20 * p_ref, 0.30)
    en, tc_list = [], []
    for n in range(n_min, n_max + 1):
        tp = t0_init + n * p_ref
        m = (t > tp - wh) & (t < tp + wh)
        if np.sum(m) >= 15:
            st, sf = t[m], f[m]
            thr = np.percentile(sf, 35)
            dp = sf <= thr
            if np.sum(dp) >= 5:
                w = np.clip(thr - sf[dp], 0, None) ** 2
                if np.sum(w) > 0:
                    tc = float(np.sum(st[dp] * w) / np.sum(w))
                    if abs(tc - tp) < wh * 0.7:
                        en.append(n)
                        tc_list.append(tc)

    p_err = np.nan
    if len(en) >= 3:
        en_a, tc_a = np.array(en, float), np.array(tc_list, float)
        sl, ic = np.polyfit(en_a, tc_a, 1)
        res = tc_a - (sl * en_a + ic)
        mad = 1.4826 * np.median(np.abs(res - np.median(res)))
        ge = np.abs(res - np.median(res)) <= max(3.5 * mad, 0.005)
        if np.sum(ge) >= 3:
            c, cov = np.polyfit(en_a[ge], tc_a[ge], 1, cov=True)
            p_final, t0_final, p_err = float(c[0]), float(c[1]), float(np.sqrt(cov[0, 0]))
        else:
            p_final, t0_final = float(sl), float(ic)
    else:
        p_final, t0_final = p_ref, t0_init

    # Re-check VSX classification with refined period!
    vsx_list = query_vsx_api(float(row["ra"]), float(row["dec"]), radius_deg=0.015)
    vsx_status, vsx_desc = classify_vsx_match(vsx_list, p_final)
    if vsx_status == "ALREADY_IN_VSX":
        return None

    # Measure depths, secondary phase, durations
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
    if len(s_idx) > 0:
        bs = s_idx[int(np.nanargmin(b_norm[s_idx]))]
        sec_phase = float(bc[bs])
        sec_depth = max(0.0, 1.0 - float(b_norm[bs]))
    else:
        sec_phase, sec_depth = 0.5, 0.0

    ph_cb = ((bc + 0.5) % 1.0) - 0.5
    in_pb = (np.abs(ph_cb) < 0.25) & v & (b_norm < 1.0 - max(0.002, 0.15 * pri_depth))
    pri_dur_ph = float(np.max(ph_cb[in_pb]) - np.min(ph_cb[in_pb]) + 0.005) if np.sum(in_pb) >= 2 else np.nan
    pri_dur_hr = pri_dur_ph * p_final * 24.0 if np.isfinite(pri_dur_ph) else np.nan

    oot_b = v & (np.abs(ph_cb) > 0.15) & (np.abs(bc - sec_phase) > 0.15)
    oot_ratio = float(np.nanpercentile(b_norm[oot_b], 90) - np.nanpercentile(b_norm[oot_b], 10)) / max(pri_depth, 1e-4) if np.sum(oot_b) > 10 else 0.0

    is_ecc = (sec_depth >= 0.004) and (abs(sec_phase - 0.5) > 0.025)
    if pri_depth >= 0.01 and oot_ratio < 0.25 and (np.isfinite(pri_dur_ph) and pri_dur_ph < 0.25):
        vsx_type = "EA (eccentric)" if is_ecc else "EA"
    elif pri_depth >= 0.02 and sec_depth >= 0.01:
        vsx_type = "EW" if (abs(pri_depth - sec_depth) / max(pri_depth, 1e-4) < 0.25 and p_final < 0.7) else ("EB" if oot_ratio >= 0.25 else ("EA (eccentric)" if is_ecc else "EA"))
    else:
        vsx_type = "PER/EB"

    # Query ESA Gaia DR3 host info
    gdf = query_gaia_esa(float(row["ra"]), float(row["dec"]), radius_arcsec=42.0, g_max=19.0)
    gaia_id, gaia_g, gaia_ruwe, n_nb = "", np.nan, np.nan, -1
    if len(gdf) > 0:
        host = gdf.iloc[0]
        gaia_id = str(int(host["source_id"]))
        gaia_g = round(float(host["phot_g_mean_mag"]), 3) if pd.notna(host["phot_g_mean_mag"]) else np.nan
        gaia_ruwe = round(float(host["ruwe"]), 3) if pd.notna(host["ruwe"]) else np.nan
        n_nb = int(len(gdf.iloc[1:][gdf.iloc[1:]["phot_g_mean_mag"] <= host["phot_g_mean_mag"] + 2.5])) if len(gdf) > 1 else 0

    # Render VSX-ready 3-panel PNG
    out_png = os.path.join(PLOT_DIR, f"tic_{tic}_vsx_phase.png")
    fig = plt.figure(figsize=(12, 7.0))
    gs = fig.add_gridspec(2, 2, height_ratios=[1.0, 1.15], hspace=0.35, wspace=0.25)
    ax_f = fig.add_subplot(gs[0, :])
    ax_p = fig.add_subplot(gs[1, 0])
    ax_z = fig.add_subplot(gs[1, 1])

    ax_f.scatter(t, f_norm, s=0.8, c="black", alpha=0.35, rasterized=True)
    ax_f.set_xlabel("Time (BTJD = BJD_TDB - 2457000)")
    ax_f.set_ylabel("Norm. TESS Flux")
    ax_f.set_title(
        f"TIC {tic} ({row['simbad_id']}) [{vsx_status}] | {vsx_type} | Tmag={row['tmag']:.2f}, G={gaia_g}, CROWDSAP={csap_p:.3f} | P={p_final:.6f} d, BJD0={t0_final+2457000:.5f}",
        fontsize=9.5, fontweight="bold",
    )

    ax_p.scatter(ph, f_norm, s=1.0, c="steelblue", alpha=0.25, rasterized=True)
    ax_p.plot(bc[v], b_norm[v], c="crimson", lw=1.6)
    ax_p.set_xlim(0, 1)
    ax_p.set_xlabel(f"Orbital Phase (P = {p_final:.6f} d)")
    ax_p.set_ylabel("Norm. TESS Flux")
    ax_p.set_title(f"Phase Curve | Pri={pri_depth*100:.2f}%, Sec={sec_depth*100:.2f}% @ ph={sec_phase:.3f}", fontsize=9)

    half_hr = min(max((pri_dur_hr if np.isfinite(pri_dur_hr) else 4.0) * 1.5, 3.0), p_final * 12.0 * 0.45)
    mp = np.abs(ph_c * p_final * 24.0) <= half_hr
    ax_z.scatter(ph_c[mp] * p_final * 24.0, f_norm[mp], s=2.5, c="navy", alpha=0.45, label="Primary (0.0)", rasterized=True)
    phs = ((ph - sec_phase + 0.5) % 1.0) - 0.5
    ms = np.abs(phs * p_final * 24.0) <= half_hr
    ax_z.scatter(phs[ms] * p_final * 24.0, f_norm[ms], s=2.5, c="crimson", alpha=0.40, label=f"Secondary ({sec_phase:.3f})", rasterized=True)
    ax_z.set_xlim(-half_hr, half_hr)
    ax_z.set_xlabel("Hours from Eclipse Center")
    ax_z.set_ylabel("Norm. TESS Flux")
    ax_z.set_title(f"Eclipse Zoom | Dur~{pri_dur_hr:.2f}h ({pri_dur_ph*100:.1f}%P) | mom_sig={row['mom_dr_sig']} | nb42={n_nb}", fontsize=8.5)
    ax_z.legend(fontsize=8, loc="lower right")

    plt.savefig(out_png, dpi=140, bbox_inches="tight")
    plt.close(fig)

    return {
        "tic": tic,
        "vsx_status": vsx_status,
        "vsx_existing": vsx_desc,
        "simbad_id": row["simbad_id"],
        "simbad_otype": row["simbad_otype"],
        "ra_deg": round(float(row["ra"]), 6),
        "dec_deg": round(float(row["dec"]), 6),
        "tmag": round(float(row["tmag"]), 3),
        "gaia_source_id": gaia_id,
        "gaia_gmag": gaia_g,
        "gaia_ruwe": gaia_ruwe,
        "n_bright_nb42": n_nb,
        "is_multi_s91_s92": bool(row["is_multi_s91_s92"]),
        "crowdsap_p": round(csap_p, 4),
        "crowdsap_s": round(csap_s, 4) if np.isfinite(csap_s) else np.nan,
        "depth_s91_pct": round(d_s1 * 100.0, 2) if np.isfinite(d_s1) else np.nan,
        "depth_s92_pct": round(d_s2 * 100.0, 2) if np.isfinite(d_s2) else np.nan,
        "mom_dr_sig": row["mom_dr_sig"],
        "sap_ratio": row["sap_ratio"],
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
        "plot_path": out_png,
    }


def main():
    t0_all = time.time()

    # PART 1: Localize TIC 196907008 NEB via TPF
    try:
        p1_res = run_part1_tpf_localization()
    except Exception as e:
        print(f"  PART 1 ERROR: {e}", flush=True)
        p1_res = None

    # PART 2: Scan 2,000 FRESH S91+S92 targets
    known_tics = fetch_known_exofop_tics()
    targets = fetch_fresh_targets(known_tics, target_count=2000)

    print(f"  [2.1] Scanning {len(targets)} fresh targets (CROWDSAP>0.7, SAP>0.45, mom_dr_sig<5) with 20 threads...", flush=True)
    t_scan = time.time()
    hits = []
    done = 0
    with ThreadPoolExecutor(max_workers=20) as ex:
        futs = [ex.submit(scan_one_r2, item) for item in targets]
        for fut in as_completed(futs):
            done += 1
            res = fut.result()
            if res is not None:
                hits.append(res)
            if done % 250 == 0 or done == len(targets):
                print(f"        ...scanned {done}/{len(targets)} ({time.time()-t_scan:.1f}s), {len(hits)} on-target hits", flush=True)

    print(f"  [2.2] Scan done in {time.time()-t_scan:.1f}s: {len(hits)} on-target variable hits.", flush=True)
    if not hits:
        print("No hits found in Part 2.", flush=True)
        return

    df_hits = pd.DataFrame(hits).sort_values("score", ascending=False).reset_index(drop=True)
    df_hits.to_csv(os.path.join(OUT_DIR, "round2_raw_ontarget_hits.csv"), index=False)

    # Cross-match ALL hits against Harvard SIMBAD + AAVSO VSX API!
    print(f"  [2.3] Cross-matching {len(df_hits)} hits against Harvard SIMBAD & AAVSO VSX API...", flush=True)
    def _check_cat(rdict):
        ra, dec = float(rdict["ra"]), float(rdict["dec"])
        sim = query_simbad(ra, dec, radius_arcsec=15.0)
        rdict.update(sim)
        if sim.get("simbad_known_var") is True:
            rdict["vsx_pre_status"] = "SIMBAD_KNOWN"
            rdict["vsx_pre_desc"] = ""
            return rdict
        vsx = query_vsx_api(ra, dec, radius_deg=0.015)
        st, desc = classify_vsx_match(vsx, float(rdict["ls_period_d"]))
        rdict["vsx_pre_status"] = st
        rdict["vsx_pre_desc"] = desc
        return rdict

    checked = []
    with ThreadPoolExecutor(max_workers=10) as ex:
        futs = [ex.submit(_check_cat, row.to_dict()) for _, row in df_hits.iterrows()]
        for fut in as_completed(futs):
            checked.append(fut.result())

    df_chk = pd.DataFrame(checked).sort_values("score", ascending=False).reset_index(drop=True)
    df_chk.to_csv(os.path.join(OUT_DIR, "round2_crossmatched_hits.csv"), index=False)
    print("        Catalog breakdown:", df_chk["vsx_pre_status"].value_counts().to_dict(), flush=True)

    # Keep UNCATALOGUED and VSX_REVISION (prioritize UNCATALOGUED + multi-sector + EA_CAND)
    surv = df_chk[df_chk["vsx_pre_status"].isin(["UNCATALOGUED", "VSX_REVISION"])].copy()
    surv["prio"] = (
        surv["score"]
        + (surv["vsx_pre_status"] == "UNCATALOGUED").astype(float) * 30.0
        + surv["is_multi_s91_s92"].astype(float) * 20.0
        + (surv["cand_class"] == "EA_CAND").astype(float) * 15.0
    )
    surv = surv.sort_values("prio", ascending=False).head(15).reset_index(drop=True)
    print(f"  [2.4] Refining & plotting top {len(surv)} UNCATALOGUED / VSX_REVISION survivors...", flush=True)

    final_rows = []
    for idx, row in surv.iterrows():
        print(f"        [{idx+1}/{len(surv)}] TIC {int(row['tic'])} ({row['vsx_pre_status']}, {row['cand_class']}, T={row['tmag']:.2f})...", flush=True)
        try:
            res = refine_and_plot_survivor(row)
            if res is not None:
                final_rows.append(res)
                print(
                    f"            -> {res['vsx_status']} | {res['vsx_type']} | P={res['period_d']:.6f}d | "
                    f"Pri={res['pri_depth_pct']:.2f}%, Sec={res['sec_depth_pct']:.2f}% @ {res['sec_phase']:.3f} | "
                    f"CROWDSAP={res['crowdsap_p']}/{res['crowdsap_s']}",
                    flush=True,
                )
            else:
                print("            -> Filtered out during S91/S92 consistency or refined VSX check.", flush=True)
        except Exception as e:
            print(f"            -> Error: {e}", flush=True)

    df_final = pd.DataFrame(final_rows)
    out_csv = os.path.join(OUT_DIR, "round2_top_variables.csv")
    df_final.to_csv(out_csv, index=False)
    print(f"\n[DONE] Total elapsed: {time.time()-t0_all:.1f}s. Saved {len(df_final)} verified Round-2 candidates to {out_csv}", flush=True)


if __name__ == "__main__":
    main()
