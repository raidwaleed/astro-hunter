import os, json, warnings, requests
import numpy as np
import pandas as pd
from io import StringIO
import lightkurve as lk

warnings.filterwarnings('ignore')
OUT_DIR = "/Users/a2251/.gemini/antigravity/scratch/astro-hunter/swarm_verified/exoplanets_all_angles"
os.makedirs(OUT_DIR, exist_ok=True)

S = requests.Session()
S.headers.update({"User-Agent": "AstroHunter-Verifier/2.0"})

TARGETS = [
    {"tic": 78893174, "label": "Angle3_TIC78893174_BD-21_1638", "ra": 103.418097123414, "dec": -22.1271017941834, "P0": 8.20797, "T0": 4303.01797, "dur_hr": 3.37},
    {"tic": 63448792, "label": "Angle2_TIC63448792_S75_Single", "ra": 292.88399, "dec": 44.06919, "P0": None, "T0": 3364.9065, "dur_hr": 13.74},
]

def check_nea(ra, dec):
    url = "https://exoplanetarchive.ipac.caltech.edu/TAP/sync"
    res = {}
    for tbl, cols in [
        ("pscomppars", "pl_name, hostname, pl_orbper, pl_rade, ra, dec"),
        ("cumulative", "kepoi_name, kepler_name, koi_disposition, koi_period, koi_prad, koi_depth, ra, dec"),
    ]:
        q = f"SELECT {cols} FROM {tbl} WHERE CONTAINS(POINT('ICRS', ra, dec), CIRCLE('ICRS', {ra}, {dec}, 0.01))=1"
        try:
            r = S.get(url, params={"query": q, "format": "json"}, timeout=20)
            res[tbl] = r.json() if r.status_code == 200 else {"status": r.status_code, "text": r.text[:150]}
        except Exception as e:
            res[tbl] = {"error": str(e)}
    return res

def check_simbad(ra, dec):
    url = "https://simbad.harvard.edu/simbad/sim-tap/sync"
    q = f"SELECT TOP 5 main_id, otype, otypes, sp_type, ra, dec FROM basic WHERE CONTAINS(POINT('ICRS', ra, dec), CIRCLE('ICRS', {ra}, {dec}, 0.0083))=1"
    try:
        r = S.post(url, data={"REQUEST": "doQuery", "LANG": "ADQL", "FORMAT": "json", "QUERY": q}, timeout=20)
        r.raise_for_status()
        d = r.json()
        cols = [c["name"] for c in d["metadata"]]
        return [dict(zip(cols, row)) for row in d["data"]]
    except Exception as e:
        return [{"error": str(e)}]

def check_gaia(ra, dec):
    q = f"""SELECT TOP 15 source_id, ra, dec, phot_g_mean_mag, bp_rp, parallax, ruwe, non_single_star,
            teff_gspphot, logg_gspphot, distance_gspphot,
            DISTANCE(POINT('ICRS', ra, dec), POINT('ICRS', {ra}, {dec}))*3600.0 AS sep_as
            FROM gaiadr3.gaia_source
            WHERE 1=CONTAINS(POINT('ICRS', ra, dec), CIRCLE('ICRS', {ra}, {dec}, 0.0117))
            ORDER BY sep_as ASC"""
    try:
        r = S.post("https://gea.esac.esa.int/tap-server/tap/sync",
                   data={"REQUEST": "doQuery", "LANG": "ADQL", "FORMAT": "csv", "QUERY": q}, timeout=25)
        r.raise_for_status()
        return pd.read_csv(StringIO(r.text)).to_dict(orient="records")
    except Exception as e:
        return [{"error": str(e)}]

def check_exofop(tic):
    try:
        r = S.get(f"https://exofop.ipac.caltech.edu/tess/target.php?id={tic}&json", timeout=20)
        r.raise_for_status()
        d = r.json()
        return {"n_tois": len(d.get("tois", [])), "n_ctois": len(d.get("ctois", [])),
                "n_tces": len(d.get("tces", [])), "notes": d.get("notes", [])[:3]}
    except Exception as e:
        return {"error": str(e)}

def check_vsx(ra, dec):
    try:
        r = S.get("https://www.aavso.org/vsx/index.php",
                  params={"view": "api.list", "ra": f"{ra:.6f}", "dec": f"{dec:.6f}", "radius": "0.0167", "format": "json"}, timeout=20)
        return r.json() if (r.status_code == 200 and r.text.strip().startswith("{")) else {"status": r.status_code}
    except Exception as e:
        return {"error": str(e)}

results = []
for tgt in TARGETS:
    tic, ra, dec = tgt["tic"], tgt["ra"], tgt["dec"]
    print(f"\n================ {tgt['label']} (TIC {tic}) ================")
    nea = check_nea(ra, dec)
    print("NASA Exoplanet Archive (pscomppars + Kepler KOI):", nea)
    sim = check_simbad(ra, dec)
    print("SIMBAD (30\"):", sim[:3])
    gaia = check_gaia(ra, dec)
    print("Gaia primary:", gaia[0] if gaia else None, "| n_neighbors<42\":", max(0, len(gaia)-1))
    exofop = check_exofop(tic)
    print("ExoFOP:", exofop)
    vsx = check_vsx(ra, dec)
    print("VSX (60\"):", str(vsx)[:250])

    # Search all TESS SPOC 2-min sectors
    sec_list, sec_checks = [], []
    try:
        sr = lk.search_lightcurve(f"TIC {tic}", author="SPOC", exptime=120)
        print(f"SPOC 2-min sectors found: {len(sr)}")
        for i, row in enumerate(sr.table):
            m_name = str(row["mission"])
            sec_list.append(m_name)
            try:
                lc = sr[i].download()
                t = np.array(lc.time.value, float)
                f = np.array(lc.flux.value, float)
                ok = np.isfinite(t) & np.isfinite(f)
                t, f = t[ok], f[ok] / np.nanmedian(f[ok])
                if tgt["P0"] is not None:
                    P0, T0 = tgt["P0"], tgt["T0"]
                    ph = ((t - T0 + 0.5*P0) % P0) / P0 - 0.5
                    dur_ph = (tgt["dur_hr"] / 24.0) / P0
                    in_tr = np.abs(ph) < (dur_ph * 0.45)
                    oot = (np.abs(ph) > dur_ph * 1.2) & (np.abs(ph) < 0.25)
                    if np.sum(in_tr) >= 5 and np.sum(oot) >= 30:
                        dep = (np.nanmedian(f[oot]) - np.nanmedian(f[in_tr])) * 1e6
                        err = (np.nanstd(f[oot]) / np.sqrt(np.sum(in_tr))) * 1e6
                        snr = dep / err if err > 0 else 0
                        rec = {"sector": m_name, "depth_ppm": round(float(dep), 1), "err_ppm": round(float(err), 1), "snr": round(float(snr), 2), "n_in": int(np.sum(in_tr))}
                        sec_checks.append(rec)
                        print("  ", rec)
                else:
                    # Single transit: search for any dips > 0.3% lasting >= 2h
                    deep = f < 0.9965
                    if np.sum(deep) >= 15:
                        td = t[deep]
                        splits = np.where(np.diff(td) > 0.5)[0] + 1
                        for g in np.split(td, splits):
                            if len(g) >= 15:
                                rec = {"sector": m_name, "btjd": round(float(np.median(g)), 4), "dur_hr": round(float((g[-1]-g[0])*24), 2), "depth_ppm": round(float((1-np.nanpercentile(f[(t>=g[0])&(t<=g[-1])], 10))*1e6), 0)}
                                sec_checks.append(rec)
                                print("   DIP:", rec)
            except Exception as e:
                print(f"   {m_name} err: {e}")
    except Exception as e:
        print("MAST search err:", e)

    results.append({"target": tgt, "nea": nea, "simbad": sim[:3], "gaia_primary": gaia[0] if gaia else None,
                    "gaia_n_nb42": max(0, len(gaia)-1), "exofop": exofop, "vsx": vsx,
                    "spoc_sectors": sec_list, "sector_checks": sec_checks})

with open(os.path.join(OUT_DIR, "top_exoplanets_deep_check.json"), "w") as f:
    json.dump(results, f, indent=2, default=str)
print("\nSaved top_exoplanets_deep_check.json")
