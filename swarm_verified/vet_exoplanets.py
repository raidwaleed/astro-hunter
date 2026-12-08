import os
import json
import time
import warnings
import urllib.parse
import requests
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from astropy.io import fits
import lightkurve as lk

warnings.filterwarnings('ignore')

OUT_DIR = "/Users/a2251/.gemini/antigravity/scratch/astro-hunter/swarm_verified"
PLOT_DIR = os.path.join(OUT_DIR, "plots")
os.makedirs(PLOT_DIR, exist_ok=True)

CAND_CSV = "/Users/a2251/.gemini/antigravity/scratch/astro-hunter/swarm_tess_planets/top_planet_candidates.csv"
df = pd.read_csv(CAND_CSV)

SESSION = requests.Session()
SESSION.headers.update({"User-Agent": "AstroHunter-Verifier/1.0"})

def query_simbad(ra, dec, radius_arcsec=30.0):
    url = "https://simbad.harvard.edu/simbad/sim-tap/sync"
    r_deg = radius_arcsec / 3600.0
    adql = f"""
    SELECT TOP 10
        main_id, otype, otypes, ra, dec, sp_type, rvz_radvel,
        DISTANCE(POINT('ICRS', ra, dec), POINT('ICRS', {ra}, {dec})) * 3600.0 AS sep_arcsec
    FROM basic
    WHERE CONTAINS(POINT('ICRS', ra, dec), CIRCLE('ICRS', {ra}, {dec}, {r_deg})) = 1
    ORDER BY sep_arcsec ASC
    """
    try:
        r = SESSION.post(url, data={"REQUEST": "doQuery", "LANG": "ADQL", "FORMAT": "json", "QUERY": adql}, timeout=25)
        r.raise_for_status()
        data = r.json()
        cols = [c["name"] for c in data["metadata"]]
        rows = [dict(zip(cols, row)) for row in data["data"]]
        return rows
    except Exception as e:
        return [{"error": str(e)}]

def query_gaia_dr3(ra, dec, radius_arcsec=42.0):
    from io import StringIO
    r_deg = radius_arcsec / 3600.0
    # Try NOIRLab TAP first (short 12s timeout), then fallback to ESA Gaia Archive TAP
    adql_noir = f"""
    SELECT TOP 30
        source_id, ra, dec, phot_g_mean_mag, bp_rp, parallax, parallax_error,
        ruwe, non_single_star, ipd_gof_harmonic_amplitude,
        radial_velocity, radial_velocity_error,
        teff_gspphot, logg_gspphot, distance_gspphot,
        q3c_dist(ra, dec, {ra}, {dec}) * 3600.0 AS sep_arcsec
    FROM gaia_dr3.gaia_source
    WHERE q3c_radial_query(ra, dec, {ra}, {dec}, {r_deg})
    ORDER BY sep_arcsec ASC
    """
    try:
        r = SESSION.post("https://datalab.noirlab.edu/tap/sync",
                         data={"REQUEST": "doQuery", "LANG": "ADQL", "FORMAT": "csv", "QUERY": adql_noir}, timeout=12)
        r.raise_for_status()
        return pd.read_csv(StringIO(r.text)).to_dict(orient="records")
    except Exception:
        pass
    # Fallback: ESA Gaia Archive TAP
    adql_esa = f"""
    SELECT TOP 30
        source_id, ra, dec, phot_g_mean_mag, bp_rp, parallax, parallax_error,
        ruwe, non_single_star, ipd_gof_harmonic_amplitude,
        radial_velocity, radial_velocity_error,
        teff_gspphot, logg_gspphot, distance_gspphot,
        DISTANCE(POINT('ICRS', ra, dec), POINT('ICRS', {ra}, {dec})) * 3600.0 AS sep_arcsec
    FROM gaiadr3.gaia_source
    WHERE 1=CONTAINS(POINT('ICRS', ra, dec), CIRCLE('ICRS', {ra}, {dec}, {r_deg}))
    ORDER BY sep_arcsec ASC
    """
    try:
        r = SESSION.post("https://gea.esac.esa.int/tap-server/tap/sync",
                         data={"REQUEST": "doQuery", "LANG": "ADQL", "FORMAT": "csv", "QUERY": adql_esa}, timeout=25)
        r.raise_for_status()
        return pd.read_csv(StringIO(r.text)).to_dict(orient="records")
    except Exception as e:
        return [{"error": str(e)}]

def query_exofop(tic):
    url = f"https://exofop.ipac.caltech.edu/tess/target.php?id={int(tic)}&json"
    try:
        r = SESSION.get(url, timeout=25)
        r.raise_for_status()
        data = r.json()
        summary = {}
        basic = data.get("basic_info", {})
        summary["tois"] = data.get("tois", [])
        summary["ctois"] = data.get("ctois", [])
        summary["tces"] = data.get("tces", [])
        summary["stellar_params"] = data.get("stellar_parameters", [])[:2]
        summary["notes"] = data.get("notes", [])[:5]
        summary["tfopwg_disp"] = [t.get("tfopwg_disp") for t in summary["tois"]] if summary["tois"] else []
        return summary
    except Exception as e:
        return {"error": str(e)}

def download_fits(url, tic, sector):
    fpath = os.path.join(OUT_DIR, f"tic{int(tic)}_s{int(sector)}.fits")
    if not os.path.exists(fpath):
        r = SESSION.get(url, timeout=60)
        r.raise_for_status()
        with open(fpath, "wb") as f:
            f.write(r.content)
    return fpath

def analyze_fits_event(fpath, btjd_center, dur_hr, period=None):
    with fits.open(fpath) as hdul:
        hdr0 = hdul[0].header
        data = hdul[1].data
        t = np.array(data["TIME"], dtype=float)
        pdc = np.array(data["PDCSAP_FLUX"], dtype=float)
        sap = np.array(data["SAP_FLUX"], dtype=float)
        bkg = np.array(data["SAP_BKG"], dtype=float)
        q = np.array(data["QUALITY"], dtype=int)
        mc1 = np.array(data["MOM_CENTR1"], dtype=float)
        mc2 = np.array(data["MOM_CENTR2"], dtype=float)
        pc1 = np.array(data["POS_CORR1"], dtype=float)
        pc2 = np.array(data["POS_CORR2"], dtype=float)
        crowdsap = hdul[1].header.get("CROWDSAP", np.nan)
        flfrcsap = hdul[1].header.get("FLFRCSAP", np.nan)

    valid = np.isfinite(t) & np.isfinite(pdc) & (q == 0)
    t_v = t[valid]
    pdc_v = pdc[valid] / np.nanmedian(pdc[valid])
    sap_v = sap[valid] / np.nanmedian(sap[valid])
    bkg_v = bkg[valid]
    mc1_v = mc1[valid]
    mc2_v = mc2[valid]
    pc1_v = pc1[valid]
    pc2_v = pc2[valid]

    # Check if there is a momentum dump or quality flag near btjd_center
    dur_d = dur_hr / 24.0
    near_all = np.isfinite(t) & (np.abs(t - btjd_center) < max(0.5, dur_d * 2))
    q_near = q[near_all]
    n_bad_q = int(np.sum(q_near != 0))
    n_mom_dump = int(np.sum((q_near & 32) != 0))
    # Distance to nearest gap (> 0.05 d = 1.2 hr)
    dt = np.diff(t_v)
    gap_idx = np.where(dt > 0.05)[0]
    gap_times = []
    for idx in gap_idx:
        gap_times.append((t_v[idx], t_v[idx+1]))
    min_gap_dist_hr = 999.0
    for g1, g2 in gap_times:
        d1 = abs(btjd_center - g1) * 24.0
        d2 = abs(btjd_center - g2) * 24.0
        min_gap_dist_hr = min(min_gap_dist_hr, d1, d2)
    # Also distance to start/end of sector
    edge_dist_hr = min(abs(btjd_center - t_v[0]), abs(t_v[-1] - btjd_center)) * 24.0

    # Local window around transit (± 1.5 days)
    loc = np.abs(t_v - btjd_center) < 1.5
    in_tr = np.abs(t_v - btjd_center) < (dur_d * 0.45)
    oot = (np.abs(t_v - btjd_center) > (dur_d * 0.75)) & (np.abs(t_v - btjd_center) < max(0.6, dur_d * 3.0))

    res = {
        "crowdsap": float(crowdsap) if np.isfinite(crowdsap) else None,
        "flfrcsap": float(flfrcsap) if np.isfinite(flfrcsap) else None,
        "t_min": float(t_v[0]),
        "t_max": float(t_v[-1]),
        "n_bad_q_near": n_bad_q,
        "n_mom_dump_near": n_mom_dump,
        "min_gap_dist_hr": round(float(min_gap_dist_hr), 2),
        "edge_dist_hr": round(float(edge_dist_hr), 2),
        "n_in_tr": int(np.sum(in_tr)),
        "n_oot": int(np.sum(oot)),
    }

    if np.sum(in_tr) > 3 and np.sum(oot) > 10:
        # Linearly detrend OOT for flux and centroids
        def detrend_shift(arr):
            mask_oot = oot & np.isfinite(arr)
            mask_in = in_tr & np.isfinite(arr)
            if np.sum(mask_oot) < 5 or np.sum(mask_in) < 3:
                return np.nan, np.nan
            c = np.polyfit(t_v[mask_oot] - btjd_center, arr[mask_oot], 1)
            resid_oot = arr[mask_oot] - np.polyval(c, t_v[mask_oot] - btjd_center)
            resid_in = arr[mask_in] - np.polyval(c, t_v[mask_in] - btjd_center)
            shift = np.nanmedian(resid_in) - np.nanmedian(resid_oot)
            err = np.nanstd(resid_oot) / np.sqrt(len(resid_in))
            sig = shift / err if err > 0 else np.nan
            return float(shift), float(sig)

        pdc_depth, pdc_sig = detrend_shift(pdc_v)
        sap_depth, sap_sig = detrend_shift(sap_v)
        bkg_shift, bkg_sig = detrend_shift(bkg_v)
        dx, dx_sig = detrend_shift(mc1_v)
        dy, dy_sig = detrend_shift(mc2_v)
        px, px_sig = detrend_shift(pc1_v)
        py, py_sig = detrend_shift(pc2_v)
        dr = float(np.hypot(dx, dy)) if np.isfinite(dx) and np.isfinite(dy) else np.nan
        dr_sig = float(np.hypot(dx_sig, dy_sig)) if np.isfinite(dx_sig) and np.isfinite(dy_sig) else np.nan

        # Also check V-shape vs U-shape: compare inner 30% vs outer wings, or kurtosis/flatness
        # Check if there is an upward spike / flare / step function before or after
        oot_left = (t_v < btjd_center - dur_d * 0.75) & (t_v > btjd_center - max(0.6, dur_d * 3.0))
        oot_right = (t_v > btjd_center + dur_d * 0.75) & (t_v < btjd_center + max(0.6, dur_d * 3.0))
        step_ppm = np.nan
        if np.sum(oot_left) > 5 and np.sum(oot_right) > 5:
            step_ppm = float((np.nanmedian(pdc_v[oot_right]) - np.nanmedian(pdc_v[oot_left])) * 1e6)

        res.update({
            "pdc_depth_ppm": round(-pdc_depth * 1e6, 1),
            "pdc_depth_sig": round(-pdc_sig, 2),
            "sap_depth_ppm": round(-sap_depth * 1e6, 1),
            "sap_depth_sig": round(-sap_sig, 2),
            "bkg_shift": round(bkg_shift, 2) if np.isfinite(bkg_shift) else None,
            "bkg_sig": round(bkg_sig, 2) if np.isfinite(bkg_sig) else None,
            "mom_dx_px": round(dx, 5) if np.isfinite(dx) else None,
            "mom_dy_px": round(dy, 5) if np.isfinite(dy) else None,
            "mom_dr_px": round(dr, 5) if np.isfinite(dr) else None,
            "mom_dr_sig": round(dr_sig, 2) if np.isfinite(dr_sig) else None,
            "pos_dx_px": round(px, 5) if np.isfinite(px) else None,
            "pos_dy_px": round(py, 5) if np.isfinite(py) else None,
            "oot_step_ppm": round(step_ppm, 1) if np.isfinite(step_ppm) else None,
        })

    arrays = (t_v, pdc_v, sap_v, bkg_v, mc1_v, mc2_v, pc1_v, pc2_v)
    return res, arrays

def check_all_sectors(tic):
    try:
        sr = lk.search_lightcurve(f"TIC {int(tic)}", author="SPOC", exptime=120)
        sectors = []
        if len(sr) > 0:
            for row in sr.table:
                sectors.append(str(row["mission"]))
        return sectors, sr
    except Exception as e:
        return [f"error: {e}"], None

results = []

for idx, row in df.iterrows():
    tic = int(row["tic"])
    sector = int(row["sector"])
    ra = float(row["ra"])
    dec = float(row["dec"])
    btjd = float(row["btjd"])
    dur_hr = float(row["duration_hr"])
    period = float(row["period_est_d"]) if pd.notna(row["period_est_d"]) else None
    furl = row["furl"]

    print(f"\n================ TIC {tic} (S{sector}) ================")
    simbad = query_simbad(ra, dec, 30.0)
    print(f"SIMBAD (30\"): {simbad[:3]}")

    gaia = query_gaia_dr3(ra, dec, 42.0)
    if gaia and "error" not in gaia[0]:
        p0 = gaia[0]
        print(f"Gaia primary: G={p0.get('phot_g_mean_mag'):.2f}, BP-RP={p0.get('bp_rp')}, plx={p0.get('parallax')}, RUWE={p0.get('ruwe')}, NSS={p0.get('non_single_star')}, RV_err={p0.get('radial_velocity_error')}, Teff={p0.get('teff_gspphot')}, logg={p0.get('logg_gspphot')}, dist={p0.get('distance_gspphot')}")
        g0 = p0.get("phot_g_mean_mag", 10.0)
        depth_frac = float(row["depth_ppm"]) / 1e6
        blends = []
        for nb in gaia[1:]:
            dg = nb.get("phot_g_mean_mag", 99) - g0
            flux_ratio = 10 ** (-0.4 * dg)
            if flux_ratio >= depth_frac * 0.5:  # could plausibly cause a deep EB blend
                blends.append({
                    "sep_arcsec": round(nb["sep_arcsec"], 2),
                    "G": round(nb["phot_g_mean_mag"], 2),
                    "dG": round(dg, 2),
                    "max_blend_depth_ppm": round(flux_ratio * 1e6, 0)
                })
        print(f"Gaia neighbors within 42\": total={len(gaia)-1}, potential blend hosts (flux_ratio >= 0.5*depth)={len(blends)}: {blends[:5]}")
    else:
        print(f"Gaia error: {gaia}")
        blends = []

    exofop = query_exofop(tic)
    print(f"ExoFOP: TOIs={len(exofop.get('tois', []))}, cTOIs={len(exofop.get('ctois', []))}, TCEs={len(exofop.get('tces', []))}, notes={len(exofop.get('notes', []))}")

    sectors, sr = check_all_sectors(tic)
    print(f"MAST SPOC 2-min sectors: {sectors}")

    fpath = download_fits(furl, tic, sector)
    ev, arrays = analyze_fits_event(fpath, btjd, dur_hr, period)
    print(f"FITS analysis: {ev}")

    # Plot 4-panel diagnostic
    t_v, pdc_v, sap_v, bkg_v, mc1_v, mc2_v, pc1_v, pc2_v = arrays
    fig, axes = plt.subplots(4, 1, figsize=(11, 11), constrained_layout=True)
    # 1. Full sector
    axes[0].plot(t_v, (pdc_v - 1)*1e3, 'k.', ms=1.5, alpha=0.5, label='PDCSAP (ppt)')
    axes[0].plot(t_v, (sap_v - 1)*1e3, 'b.', ms=1.0, alpha=0.25, label='SAP (ppt)')
    axes[0].axvline(btjd, color='r', ls='--', lw=1.2, label=f'Event BTJD {btjd:.4f}')
    if period:
        for k in range(-5, 6):
            tk = btjd + k * period
            if t_v[0] <= tk <= t_v[-1] and k != 0:
                axes[0].axvline(tk, color='orange', ls=':', lw=1.0)
    axes[0].set_title(f"TIC {tic} (S{sector}) | Tmag={row['tmag']:.2f} | Depth={ev.get('pdc_depth_ppm')} ppm (SAP {ev.get('sap_depth_ppm')} ppm) | CROWDSAP={ev.get('crowdsap')}")
    axes[0].set_ylabel("Flux (ppt)")
    axes[0].legend(loc='upper right', fontsize=8)

    # 2. Zoom around event (±1.5d)
    loc = np.abs(t_v - btjd) < 1.5
    axes[1].plot(t_v[loc] - btjd, (pdc_v[loc] - 1)*1e3, 'k.', ms=2.5, alpha=0.5, label='PDCSAP')
    axes[1].plot(t_v[loc] - btjd, (sap_v[loc] - 1)*1e3, 'b.', ms=2.0, alpha=0.35, label='SAP')
    # 20-min bins
    if np.sum(loc) > 10:
        dt_loc = t_v[loc] - btjd
        bins = np.linspace(-1.5, 1.5, 180)
        bx, by = [], []
        for i in range(len(bins)-1):
            m = (dt_loc >= bins[i]) & (dt_loc < bins[i+1])
            if np.sum(m) >= 3:
                bx.append(0.5*(bins[i]+bins[i+1]))
                by.append(np.nanmedian((pdc_v[loc][m] - 1)*1e3))
        axes[1].plot(bx, by, 'ro-', ms=3, lw=1, label='24m bin (PDCSAP)')
    axes[1].axvspan(-dur_hr/48.0, dur_hr/48.0, color='red', alpha=0.12)
    axes[1].set_ylabel("Flux (ppt)")
    axes[1].set_title(f"Zoom ±1.5d around BTJD {btjd:.4f} (dur={dur_hr}h, gap_dist={ev['min_gap_dist_hr']}h, step={ev.get('oot_step_ppm')} ppm)")
    axes[1].legend(loc='upper right', fontsize=8)

    # 3. Background flux
    axes[2].plot(t_v[loc] - btjd, bkg_v[loc], 'g.', ms=2.5, alpha=0.6, label='SAP_BKG')
    axes[2].axvspan(-dur_hr/48.0, dur_hr/48.0, color='red', alpha=0.12)
    axes[2].set_ylabel("SAP_BKG (e-/s)")
    axes[2].set_title(f"Background flux (bkg_sig={ev.get('bkg_sig')})")
    axes[2].legend(loc='upper right', fontsize=8)

    # 4. Centroids
    m1 = mc1_v[loc] - np.nanmedian(mc1_v[loc])
    m2 = mc2_v[loc] - np.nanmedian(mc2_v[loc])
    axes[3].plot(t_v[loc] - btjd, m1, 'm.', ms=2.5, alpha=0.5, label=f"MOM_CENTR1 (dx={ev.get('mom_dx_px')} px)")
    axes[3].plot(t_v[loc] - btjd, m2, 'c.', ms=2.5, alpha=0.5, label=f"MOM_CENTR2 (dy={ev.get('mom_dy_px')} px)")
    axes[3].axvspan(-dur_hr/48.0, dur_hr/48.0, color='red', alpha=0.12)
    axes[3].set_ylabel("Centroid (px)")
    axes[3].set_xlabel("Days from BTJD event")
    axes[3].set_title(f"Pixel Centroids | dr={ev.get('mom_dr_px')} px ({ev.get('mom_dr_sig')} sigma)")
    axes[3].legend(loc='upper right', fontsize=8)

    plot_path = os.path.join(PLOT_DIR, f"exoplanet_TIC_{tic}.png")
    fig.savefig(plot_path, dpi=130)
    plt.close(fig)

    results.append({
        "tic": tic,
        "sector": sector,
        "ra": ra,
        "dec": dec,
        "tmag": float(row["tmag"]),
        "simbad": simbad[:3],
        "gaia_primary": gaia[0] if gaia else {},
        "gaia_n_neighbors_42as": max(0, len(gaia)-1),
        "gaia_potential_blends": blends[:5],
        "exofop_summary": {
            "n_tois": len(exofop.get("tois", [])),
            "n_ctois": len(exofop.get("ctois", [])),
            "n_tces": len(exofop.get("tces", [])),
            "tces": exofop.get("tces", [])[:3],
            "notes": exofop.get("notes", [])[:3],
        },
        "mast_sectors": sectors,
        "fits_analysis": ev,
        "plot_path": plot_path,
    })

with open(os.path.join(OUT_DIR, "exoplanet_vetting_raw.json"), "w") as f:
    json.dump(results, f, indent=2, default=str)

print("\nSaved exoplanet_vetting_raw.json")
