import sys,os,requests
from concurrent.futures import ThreadPoolExecutor
from astroquery.mast import Observations as O
T={"277565268":"TESS","274348764":"TESS","428942240":"TESS","2442382":"Kepler","8845313":"Kepler"}
def one(tic):
    try:
        if T[tic]=="TESS": o=O.query_criteria(obs_collection="TESS",dataproduct_type="timeseries",target_name=tic)
        else: o=O.query_criteria(obs_collection="Kepler",target_name=f"kplr{int(tic):09d}")
        p=O.get_product_list(o); n=[]
        for r in p:
            f=str(r["productFilename"])
            if T[tic]=="TESS": ok=f.endswith("_lc.fits") and "fast" not in f
            else: ok=f.endswith("_llc.fits")
            if ok: n.append((f,str(r["dataURI"])))
        n=sorted(set(n)); print(tic,len(n),[x[0] for x in n][:9],flush=True); return n
    except Exception as e: print("FAIL",tic,repr(e)[:200],flush=True); return []
def g(x):
    f,u=x
    if os.path.exists("lc/"+f): return
    for k in range(4):
        try:
            r=requests.get("https://mast.stsci.edu/api/v0.1/Download/file",params={"uri":u},timeout=120)
            if r.ok: open("lc/"+f,"wb").write(r.content); return
        except Exception as e: pass
    print("FAILDL",f,flush=True)
with ThreadPoolExecutor(5) as e: L=sum(e.map(one,T),[])
with ThreadPoolExecutor(5) as e: list(e.map(g,L))
print("done",len(L))
