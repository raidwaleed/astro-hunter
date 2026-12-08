import sys, glob, numpy as np, pandas as pd
# Re-runs the TPF centroid test on stars from rejected_multisector_tce.csv files and
# compares verdicts for confirmed planets (NASA Exoplanet Archive matches) with the old ones.
# Usage: python tools/benchmark_tpf_centroid.py "<glob of rejected_multisector_tce.csv>" OUT.csv
from concurrent.futures import ThreadPoolExecutor
import os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "swarm_tess_planets", "wave3_multisector_tce"))
import multisector_tce_rescue as m
r = pd.concat([pd.read_csv(f) for f in glob.glob(sys.argv[1])]).drop_duplicates("tic")
sess = m.make_session(16)
def one(row):
    c = row.to_dict()
    try:
        out = m.query_gaia_dr3(sess, c["ra"], c["dec"]); c["_gaia_df"] = out[5]
        res = m.compute_tpf_diff(sess, c["best_lc_uri"], c)
        return dict(tic=c["tic"], tmag=c["tmag"], depth=c["pdc_depth_ppm"], old=c["tpf_flag"], old_px=c["tpf_offset_px"], old_sig=c["tpf_offset_sigma"],
                    new=res["flag"], px=res["offset_px"], sig=res.get("offset_sigma"), err=res.get("offset_err_px"), host=res.get("host_flag"), meth=res.get("centroid_method"),
                    known=str(c["nea_status"]).startswith("pscomppars"), nea=str(c["nea_status"])[:45], detail=res.get("host_detail",""))
    except Exception as e:
        return dict(tic=c["tic"], new=f"ERR {e}"[:40])
with ThreadPoolExecutor(8) as ex: rows = list(ex.map(one, [x for _, x in r.iterrows()]))
d = pd.DataFrame(rows); d.to_csv(sys.argv[2], index=False)
pd.set_option("display.width", 250); pd.set_option("display.max_rows", 300)
print(d.sort_values(["known","tmag"])[["tic","tmag","depth","old","old_px","old_sig","new","px","sig","err","host","meth","known","nea"]].round(2).to_string())
k = d[d.known == True]
print("\nKNOWN PLANETS old:", k.old.value_counts().to_dict(), " new:", k.new.value_counts().to_dict())
print("UNCATALOGUED old:", d[d.known != True].old.value_counts().to_dict(), " new:", d[d.known != True].new.value_counts().to_dict())
