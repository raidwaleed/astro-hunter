import sys,io,re,requests,numpy as np
from astropy.io import fits
sys.path[:0]=['/home/user/astro-hunter/swarm_tess_planets/wave6_hunt_2026_12','/home/user/astro-hunter']
import measure as M
from discovery_pipeline.common import mast_static as ms
tic,p,t0,dur=int(sys.argv[1]),*map(float,sys.argv[2:5]);S=[int(x) for x in sys.argv[5].split(',')]
s=requests.Session()
def seg(u,name,cols=('PDCSAP_FLUX','SAP_FLUX')):
    r=s.get('https://archive.stsci.edu/'+u,timeout=60)
    if r.status_code==404: return print(name,'none')
    r.raise_for_status();h=fits.open(io.BytesIO(r.content));d=h[1].data
    for c in cols:
        if c not in d.names: continue
        t=np.array(d['TIME'],float);f=np.array(d[c],float);q=np.array(d['QUALITY']);ok=np.isfinite(t*f)&(q==0);t,f=t[ok],f[ok]/np.median(f[ok])
        k=np.floor(t*144).astype(int);uq,i=np.unique(k,return_inverse=True);n=np.bincount(i)
        tb=np.bincount(i,t)/n;fb=np.bincount(i,f)/n
        if np.median(np.diff(t))>0.015: tb,fb=t,f
        g=dict(sector=0,t=tb,x=fb);m=M.measure([g],p,t0,dur,'x')
        print(name,c,{a:round(float(m[a]),2) for a in ('depth_ppm','err_ppm','snr_red','ntr','frac_pos','half_sig','sec_sig','oe_sig','shape') if a in m},'crowd',h[1].header.get('CROWDSAP'))
for x in S:
    d2,sp,_=ms.static_paths(tic,x)
    r=s.get('https://archive.stsci.edu/'+d2,timeout=40)
    for f in ms._TWO_MIN_FILE.findall(r.text) if r.ok else []: seg(d2+f,f'S{x} SPOC2min')
    seg(sp,f'S{x} TESS-SPOC')
