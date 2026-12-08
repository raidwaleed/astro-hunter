import json, requests
import lightkurve as lk

TIC = 365356389
RA, DEC = 47.1929863630613, 7.97861744954481
S = requests.Session()
S.headers.update({"User-Agent": "AstroHunter-Verifier/3.0"})

out = {"tic": TIC, "ra": RA, "dec": DEC}

# 1. AAVSO VSX direct API (60")
try:
    r = S.get("https://www.aavso.org/vsx/index.php",
              params={"view": "api.list", "ra": f"{RA:.6f}", "dec": f"{DEC:.6f}", "radius": "0.0167", "format": "json"}, timeout=20)
    out["vsx_60as"] = r.json() if (r.status_code == 200 and r.text.strip().startswith("{")) else {"status": r.status_code}
except Exception as e:
    out["vsx_60as"] = {"error": str(e)}
print("VSX (60\"):", out["vsx_60as"])

# 2. TESS EB Catalog (Prsa+ 2022, VizieR J/ApJS/258/16) via VizieR TAP
try:
    q = f'SELECT TOP 5 TIC, Per, BJD0, morph, RAJ2000, DEJ2000 FROM "J/ApJS/258/16/tess-ebs" WHERE TIC={TIC}'
    r = S.post("https://tapvizier.cds.unistra.fr/TAPVizieR/tap/sync",
               data={"REQUEST": "doQuery", "LANG": "ADQL", "FORMAT": "json", "QUERY": q}, timeout=25)
    out["tess_eb_prsa2022"] = r.json().get("data", []) if r.status_code == 200 else {"status": r.status_code}
except Exception as e:
    out["tess_eb_prsa2022"] = {"error": str(e)}
print("Prsa+2022 TESS EB:", out["tess_eb_prsa2022"])

# 3. All available TESS SPOC sectors (incl. post-S44)
try:
    sr = lk.search_lightcurve(f"TIC {TIC}", author="SPOC")
    out["all_spoc_sectors"] = [f"{r['mission']} ({int(r['exptime'])}s)" for r in sr.table]
except Exception as e:
    out["all_spoc_sectors"] = [str(e)]
print("All SPOC sectors:", out["all_spoc_sectors"])

with open("/Users/a2251/.gemini/antigravity/scratch/astro-hunter/swarm_verified/exoplanets_all_angles/tic365356389_final_check.json", "w") as f:
    json.dump(out, f, indent=2, default=str)
print("Saved tic365356389_final_check.json")
