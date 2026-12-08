import os, json, warnings, requests
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import lightkurve as lk

warnings.filterwarnings('ignore')
OUT_DIR = "/Users/a2251/.gemini/antigravity/scratch/astro-hunter/swarm_verified/exoplanets_all_angles"
os.makedirs(OUT_DIR, exist_ok=True)

TIC = 78893174
RA, DEC = 103.418097123414, -22.1271017941834
P0 = 8.20797
T0 = 4303.01797

S = requests.Session()
S.headers.update({"User-Agent": "AstroHunter-Verifier/2.0"})

# 1. NASA Exoplanet Archive check (cone search within 30" on pscomppars)
nea_url = "https://exoplanetarchive.ipac.caltech.edu/TAP/sync"
adql = f"SELECT pl_name, hostname, pl_orbper, pl_rade, ra, dec FROM pscomppars WHERE CONTAINS(POINT('ICRS', ra, dec), CIRCLE('ICRS', {RA}, {DEC}, 0.01))=1"
try:
    r = S.get(nea_url, params={"query": adql, "format": "json"}, timeout=20)
    nea = r.json() if r.status_code == 200 else {"status": r.status_code, "text": r.text[:200]}
except Exception as e:
    nea = {"error": str(e)}
print("NASA Exoplanet Archive (36\"):", nea)

# 2. AAVSO VSX direct API check (60")
try:
    r = S.get("https://www.aavso.org/vsx/index.php",
              params={"view": "api.list", "ra": f"{RA:.6f}", "dec": f"{DEC:.6f}", "radius": "0.0167", "format": "json"}, timeout=20)
    vsx = r.json() if (r.status_code == 200 and r.text.strip().startswith("{")) else {"status": r.status_code}
except Exception as e:
    vsx = {"error": str(e)}
print("AAVSO VSX (60\"):", str(vsx)[:300])

# 3. Search ALL TESS SPOC 2-min sectors
sectors_found = []
sector_results = []
try:
    sr = lk.search_lightcurve(f"TIC {TIC}", author="SPOC", exptime=120)
    print(f"Found {len(sr)} SPOC 2-min sectors for TIC {TIC}")
    for i, row in enumerate(sr.table):
        m_name = str(row["mission"])
        sectors_found.append(m_name)
        try:
            lc = sr[i].download()
            t = np.array(lc.time.value, float)
            f = np.array(lc.flux.value, float)
            ok = np.isfinite(t) & np.isfinite(f)
            t, f = t[ok], f[ok] / np.nanmedian(f[ok])
            # Check phase fold at P0, T0
            ph = ((t - T0 + 0.5*P0) % P0) / P0 - 0.5
            dur_ph = (3.37 / 24.0) / P0
            in_tr = np.abs(ph) < (dur_ph * 0.45)
            oot = (np.abs(ph) > dur_ph * 1.2) & (np.abs(ph) < 0.25)
            if np.sum(in_tr) >= 5 and np.sum(oot) >= 30:
                dep = (np.nanmedian(f[oot]) - np.nanmedian(f[in_tr])) * 1e6
                err = (np.nanstd(f[oot]) / np.sqrt(np.sum(in_tr))) * 1e6
                snr = dep / err if err > 0 else 0
                sector_results.append({"sector": m_name, "t_min": round(float(t[0]), 2), "t_max": round(float(t[-1]), 2),
                                       "n_in": int(np.sum(in_tr)), "depth_ppm": round(float(dep), 1), "err_ppm": round(float(err), 1), "snr": round(float(snr), 2)})
                print(f"  {m_name}: depth={dep:.1f}±{err:.1f} ppm (SNR={snr:.2f}, n_in={np.sum(in_tr)})")
            else:
                sector_results.append({"sector": m_name, "t_min": round(float(t[0]), 2), "t_max": round(float(t[-1]), 2), "n_in": int(np.sum(in_tr)), "note": "no_transit_in_window"})
                print(f"  {m_name}: n_in={np.sum(in_tr)} (transit fell in gap or outside)")
        except Exception as e:
            print(f"  {m_name} download error: {e}")
except Exception as e:
    print("MAST search error:", e)

res = {"tic": TIC, "nea_36as": nea, "vsx_60as": vsx, "spoc_2min_sectors": sectors_found, "sector_fold_at_P0": sector_results}
with open(os.path.join(OUT_DIR, "tic78893174_deep_check.json"), "w") as f:
    json.dump(res, f, indent=2, default=str)
print("Saved tic78893174_deep_check.json")
