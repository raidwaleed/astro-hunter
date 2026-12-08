import os
import json
import warnings
import requests
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from astropy.io import fits
from astropy.timeseries import LombScargle, BoxLeastSquares

warnings.filterwarnings('ignore')

OUT_DIR = "/Users/a2251/.gemini/antigravity/scratch/astro-hunter/swarm_verified"
PLOT_DIR = os.path.join(OUT_DIR, "plots")
os.makedirs(PLOT_DIR, exist_ok=True)

VAR_CSV = "/Users/a2251/.gemini/antigravity/scratch/astro-hunter/swarm_variables/top_uncatalogued_variables.csv"
df = pd.read_csv(VAR_CSV)

SESSION = requests.Session()
SESSION.headers.update({"User-Agent": "AstroHunter-Verifier/1.0"})

def query_simbad(ra, dec, radius_arcsec=30.0):
    url = "https://simbad.harvard.edu/simbad/sim-tap/sync"
    r_deg = radius_arcsec / 3600.0
    adql = f"""
    SELECT TOP 10
        main_id, otype, otypes, ra, dec, sp_type,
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
        return [dict(zip(cols, row)) for row in data["data"]]
    except Exception as e:
        return [{"error": str(e)}]

def query_gaia_dr3(ra, dec, radius_arcsec=42.0):
    from io import StringIO
    r_deg = radius_arcsec / 3600.0
    adql_noir = f"""
    SELECT TOP 20
        source_id, ra, dec, phot_g_mean_mag, bp_rp, parallax, ruwe, non_single_star,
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
    adql_esa = f"""
    SELECT TOP 20
        source_id, ra, dec, phot_g_mean_mag, bp_rp, parallax, ruwe, non_single_star,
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

def query_vsx_aavso_direct(ra, dec, radius_arcsec=60.0):
    # Try AAVSO VSX direct JSON/API endpoint (no CAPTCHA check; if blocked/HTML, report)
    url = "https://www.aavso.org/vsx/index.php"
    params = {
        "view": "api.list",
        "ra": f"{ra:.6f}",
        "dec": f"{dec:.6f}",
        "radius": f"{radius_arcsec / 3600.0:.5f}",
        "format": "json"
    }
    try:
        r = SESSION.get(url, params=params, timeout=20)
        if r.status_code == 200 and r.text.strip().startswith("{"):
            return r.json()
        return {"status": r.status_code, "note": r.text[:160].replace("\n", " ")}
    except Exception as e:
        return {"error": str(e)}

def query_vsx_vizier(ra, dec, radius_arcsec=60.0):
    # Query AAVSO VSX mirror on VizieR TAP (B/vsx/vsx)
    url = "https://tapvizier.cds.unistra.fr/TAPVizieR/tap/sync"
    r_deg = radius_arcsec / 3600.0
    adql = f"""
    SELECT TOP 5 Name, Type, Period, max, min, RAJ2000, DEJ2000,
           DISTANCE(POINT('ICRS', RAJ2000, DEJ2000), POINT('ICRS', {ra}, {dec})) * 3600.0 AS sep_arcsec
    FROM "B/vsx/vsx"
    WHERE 1=CONTAINS(POINT('ICRS', RAJ2000, DEJ2000), CIRCLE('ICRS', {ra}, {dec}, {r_deg}))
    ORDER BY sep_arcsec ASC
    """
    try:
        r = SESSION.post(url, data={"REQUEST": "doQuery", "LANG": "ADQL", "FORMAT": "json", "QUERY": adql}, timeout=25)
        r.raise_for_status()
        data = r.json()
        cols = [c["name"] for c in data["metadata"]]
        return [dict(zip(cols, row)) for row in data["data"]]
    except Exception as e:
        return [{"error": str(e)}]

def load_sector(url, tic, label):
    fpath = os.path.join(OUT_DIR, f"var_tic{int(tic)}_{label}.fits")
    if not os.path.exists(fpath):
        r = SESSION.get(url, timeout=60)
        r.raise_for_status()
        with open(fpath, "wb") as f:
            f.write(r.content)
    with fits.open(fpath) as hdul:
        d = hdul[1].data
        t = np.array(d["TIME"], dtype=float)
        f_pdc = np.array(d["PDCSAP_FLUX"], dtype=float)
        q = np.array(d["QUALITY"], dtype=int)
        crowdsap = hdul[1].header.get("CROWDSAP", np.nan)
    m = np.isfinite(t) & np.isfinite(f_pdc) & (q == 0)
    t = t[m]
    f_norm = f_pdc[m] / np.nanmedian(f_pdc[m])
    return t, f_norm, crowdsap

results = []
for idx, row in df.iterrows():
    tic = int(row["tic"])
    ra, dec = float(row["ra"]), float(row["dec"])
    print(f"\n=== TIC {tic} ({row['simbad_id']}, {row['cand_class']}) ===")
    simbad = query_simbad(ra, dec, 30.0)
    gaia = query_gaia_dr3(ra, dec, 42.0)
    vsx = query_vsx_vizier(ra, dec, 60.0)
    vsx_direct = query_vsx_aavso_direct(ra, dec, 60.0)
    print("SIMBAD:", simbad[:2])
    print("VSX (VizieR):", vsx[:2])
    print("VSX (AAVSO API):", str(vsx_direct)[:200])

    t1, f1, c1 = load_sector(row["url_secondary"], tic, "s91")
    t2, f2, c2 = load_sector(row["url_primary"], tic, "s92")
    t = np.concatenate([t1, t2])
    f = np.concatenate([f1, f2])
    order = np.argsort(t)
    t, f = t[order], f[order]

    # Refine period using BLS on combined S91+S92 (~54-day baseline)
    p_ls = float(row["ls_period_d"])
    cand_periods = []
    for mult in [0.5, 1.0, 2.0, 3.0]:
        p0 = p_ls * mult
        if 0.2 < p0 < 25.0:
            pgrid = np.linspace(p0 * 0.96, p0 * 1.04, 1500)
            bls = BoxLeastSquares(t, f)
            durs = np.linspace(min(0.02, p0*0.05), min(0.35, p0*0.25), 8)
            res = bls.power(pgrid, durs)
            best_i = int(np.argmax(res.power))
            cand_periods.append((float(res.power[best_i]), float(res.period[best_i]), float(res.transit_time[best_i]), float(res.duration[best_i]), float(res.depth[best_i])))
    cand_periods.sort(reverse=True)
    best_pow, best_p, best_t0, best_dur, best_dep = cand_periods[0]
    bjd_t0 = best_t0 + 2457000.0

    # Measure primary & secondary depths on phase-folded light curve
    phase = ((t - best_t0 + 0.5 * best_p) % best_p) / best_p - 0.5
    p_mask = np.abs(phase) < 0.03
    s_mask = (np.abs(phase - 0.5) < 0.03) | (np.abs(phase + 0.5) < 0.03)
    oot_mask = (np.abs(phase) > 0.15) & (np.abs(phase) < 0.35)
    oot_med = float(np.nanmedian(f[oot_mask])) if np.sum(oot_mask) > 10 else 1.0
    prim_dep_pct = (oot_med - float(np.nanpercentile(f[p_mask], 5))) * 100.0 if np.sum(p_mask) > 5 else np.nan
    sec_dep_pct = (oot_med - float(np.nanpercentile(f[s_mask], 5))) * 100.0 if np.sum(s_mask) > 5 else np.nan

    # Plot
    fig, axes = plt.subplots(2, 1, figsize=(10, 7), constrained_layout=True)
    axes[0].plot(t, f, 'k.', ms=1.2, alpha=0.4)
    axes[0].set_title(f"TIC {tic} ({row['simbad_id']}) | S91+S92 Combined | CROWDSAP={c1:.2f}/{c2:.2f}")
    axes[0].set_ylabel("Normalized PDCSAP Flux")
    axes[0].set_xlabel("BTJD (BJD - 2457000)")

    axes[1].plot(phase, f, 'b.', ms=1.5, alpha=0.35)
    axes[1].set_title(f"Phase-Folded | P = {best_p:.6f} d | T0 = BJD {bjd_t0:.5f} | Prim ~ {prim_dep_pct:.2f}% | Sec ~ {sec_dep_pct:.2f}%")
    axes[1].set_ylabel("Normalized Flux")
    axes[1].set_xlabel("Orbital Phase")
    plot_path = os.path.join(PLOT_DIR, f"variable_TIC_{tic}.png")
    fig.savefig(plot_path, dpi=130)
    plt.close(fig)

    results.append({
        "tic": tic,
        "simbad_id": row["simbad_id"],
        "ra": ra,
        "dec": dec,
        "tmag": float(row["tmag"]),
        "cand_class": row["cand_class"],
        "best_period_d": round(best_p, 6),
        "bjd_t0": round(bjd_t0, 5),
        "prim_depth_pct": round(prim_dep_pct, 2),
        "sec_depth_pct": round(sec_dep_pct, 2),
        "crowdsap_s91": float(c1) if np.isfinite(c1) else None,
        "crowdsap_s92": float(c2) if np.isfinite(c2) else None,
        "simbad": simbad[:2],
        "vsx_vizier": vsx[:2],
        "vsx_aavso_direct": vsx_direct,
        "gaia_primary": gaia[0] if gaia and "error" not in gaia[0] else None,
        "gaia_n_neighbors_42as": max(0, len(gaia)-1) if gaia and "error" not in gaia[0] else None,
        "plot_path": plot_path,
    })

with open(os.path.join(OUT_DIR, "variable_vetting_raw.json"), "w") as f:
    json.dump(results, f, indent=2, default=str)

print("\nSaved variable_vetting_raw.json")
