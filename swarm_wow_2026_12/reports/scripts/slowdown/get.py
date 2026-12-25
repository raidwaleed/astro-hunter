import pandas as pd,requests,os,sys
from concurrent.futures import ThreadPoolExecutor as T
D='/tmp/claude-0/s/692694774942/scratchpad/deep/more/'; n=pd.read_csv(D+'new.csv')
def u(r):
    q=str(int(r.filefracday)); return f"https://irsa.ipac.caltech.edu/ibe/data/ztf/products/sci/{q[:4]}/{q[4:8]}/{q[8:]}/ztf_{q}_{int(r.field):06d}_{r.filtercode}_c{int(r.ccdid):02d}_o_q{int(r.qid)}_sciimg.fits?center=302.899379,-2.227928&size=330arcsec&gzip=false"
def g(r):
    f=D+f'cut/{int(r.pid)}.fits'
    if os.path.exists(f) and os.path.getsize(f)>50000: return 1
    for k in range(4):
        try:
            x=requests.get(u(r),timeout=45)
            if x.ok and len(x.content)>50000: open(f,'wb').write(x.content); return 1
            c=x.status_code
        except Exception as e: c=type(e).__name__
    return c
lim=int(sys.argv[1]); L=list(n.itertuples())[:lim]
with T(4) as p: R=list(p.map(g,L))
import collections; print(collections.Counter(R))
