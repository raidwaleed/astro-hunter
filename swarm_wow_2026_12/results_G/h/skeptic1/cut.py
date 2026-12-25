import requests,sys,os
from concurrent.futures import ThreadPoolExecutor
def g(a):
    tic,ra,dec,s=a; f=f"lc/cut_{tic}_{s}.zip"
    for k in range(4):
        try:
            r=requests.get("https://mast.stsci.edu/tesscut/api/v0.1/astrocut",params=dict(ra=ra,dec=dec,y=13,x=13,sector=s),timeout=400)
            if r.ok and r.content[:2]==b"PK": open(f,"wb").write(r.content); print(f,len(r.content),flush=True); return
            print(s,r.status_code,r.text[:100],flush=True)
        except Exception as e: print(s,repr(e)[:80],flush=True)
with ThreadPoolExecutor(4) as e: list(e.map(g,[(274348764,300.51625,39.76556,s) for s in (54,55,75)]+[(277565268,311.12417,54.10194,s) for s in (57,83)]))
