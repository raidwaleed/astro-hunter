# stream SPOC 2-min LCs, keep PDCSAP in 4-min bins; up to 4 sectors per star, spread in time
import sys,re,io,glob,time,threading,os
import numpy as np,requests
from astropy.io import fits
from concurrent.futures import ThreadPoolExecutor
part=int(sys.argv[1]);NMAX=4
F={}
for g in sorted(glob.glob('dl/curl/*.txt'),key=lambda x:int(x[8:-4])):
    for f in open(g).read().split():
        if 'fast' in f: continue
        m=re.search(r's(\d{4})-(\d{16})',f);F.setdefault(m[2],[]).append((int(m[1]),f))
tics=[t for i,t in enumerate(sorted(F)) if i%2==part]
import pandas as pd
loc=threading.local()
def get(s,t,f):
    if not hasattr(loc,'s'):loc.s=requests.Session()
    u=f"https://stpubdata.s3.amazonaws.com/tess/public/tid/s{s:04d}/{t[:4]}/{t[4:8]}/{t[8:12]}/{t[12:]}/{f}"
    for k in range(4):
        try:
            r=loc.s.get(u,timeout=(10,40))
            if r.status_code==200 and len(r.content)==int(r.headers['Content-Length']):return r.content
            if r.status_code==404 and k>0:return None
        except requests.RequestException:pass
        time.sleep(1.5*2**k)
    return None
def star(t):
    o=f'lc/{t}.npz'
    if os.path.exists(o):return 1
    L=F[t]
    if len(L)>NMAX:L=[L[i] for i in np.unique(np.linspace(0,len(L)-1,NMAX).round().astype(int))]
    T=[];Y=[];M=[]
    for s,f in L:
        b=get(s,t,f)
        if b is None:print('FAIL',f,flush=True);continue
        with fits.open(io.BytesIO(b),memmap=False) as h:
            d=h[1].data;q=d['QUALITY'];x=d['TIME'];y=d['PDCSAP_FLUX'];hd=h[1].header
            g=(q&0b1010111111)==0;g&=np.isfinite(x)&np.isfinite(y)
            x=np.array(x[g],float);y=np.array(y[g],float)
            if len(x)<1000:continue
            med=np.median(y)
            i=np.floor((x-x[0])/(4/1440)).astype(int);n=np.bincount(i);ok=n>0
            xb=(np.bincount(i,x)[ok]/n[ok]);yb=np.bincount(i,y)[ok]/n[ok]
            M.append((s,hd.get('CROWDSAP') or np.nan,hd.get('FLFRCSAP') or np.nan,h[0].header.get('TESSMAG') or np.nan,med))
            if med<=0:continue
            T.append(xb);Y.append((yb/med).astype('f4'))
    if not T:return 0
    x=np.concatenate(T);y=np.concatenate(Y)
    k=(np.round((x-x[0])*86400/10)).astype('i4') if x[-1]-x[0]<2e5 else 0
    np.savez_compressed(o,t0=x[0],k=np.diff(k,prepend=0).astype('i4'),y=y.astype('f2'),m=np.array(M),sec=np.concatenate([[m[0]]*len(z) for m,z in zip([m for m in M if m[4]>0],T)]).astype('u1'))
    return 1
t0=time.time()
with ThreadPoolExecutor(3) as p:
    for i,r in enumerate(p.map(star,tics)):
        if i%100==0:print(i,len(tics),int(time.time()-t0),flush=True)
print('DONE',flush=True)
