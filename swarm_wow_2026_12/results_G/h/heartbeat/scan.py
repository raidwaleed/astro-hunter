import sys,os,json,time
sys.path.insert(0,'/home/user/astro-hunter/swarm_tess_planets/wave6_hunt_2026_12')
import numpy as np,pandas as pd,requests
from concurrent.futures import ThreadPoolExecutor
import lc
from pred import kepler
TOFF=2457000.0
def sectors(ra,dec):
    for k in range(4):
        try:
            r=requests.get('https://mast.stsci.edu/tesscut/api/v0.1/sector',params=dict(ra=ra,dec=dec,radius=0),timeout=40)
            if r.ok: return sorted({int(x['sector']) for x in r.json()['results'] if int(x['sector'])<200})
        except Exception: pass
        time.sleep(2*k+1)
    raise lc.ArchiveError('sector')
def tics(gaia_ids):
    """DR2/DR3 id -> TIC through MAST TIC v8 filter."""
    out={}
    for i in range(0,len(gaia_ids),400):
        q={"service":"Mast.Catalogs.Filtered.Tic","format":"json","params":{"columns":"ID,GAIA,Tmag,rad,mass,Teff,ra,dec","filters":[{"paramName":"GAIA","values":[str(x) for x in gaia_ids[i:i+400]]}]},"pagesize":2000}
        for k in range(4):
            r=requests.post('https://mast.stsci.edu/api/v0/invoke',data={'request':json.dumps(q)},timeout=90)
            j=r.json()
            if j.get('status')=='COMPLETE': break
            time.sleep(3)
        for x in j['data']: out[int(x['GAIA'])]=x
    return out
def prep(segs,key='sys'):
    """per-orbit pieces with 30-min bins; returns list (t,f,sig)"""
    P=[]
    for s in segs:
        f=s.get('sap'); t=s['t']
        if 'sys' in s and np.isfinite(s['sys']).mean()>.8: f=s['sys']
        if f is None: continue
        ok=np.isfinite(f); t,f=t[ok],f[ok].astype(float)
        if len(t)<300: continue
        cut=[0]+list(np.where(np.diff(t)>.7)[0]+1)+[len(t)]
        for a,b in zip(cut[:-1],cut[1:]):
            tt,ff=t[a:b],f[a:b]
            if len(tt)<150: continue
            k=np.floor(tt/(1/24)).astype(int);u,inv,c=np.unique(k,return_inverse=True,return_counts=True)
            tb=np.bincount(inv,tt)/c;fb=np.bincount(inv,ff)/c
            fb=fb/np.median(fb)
            g=(tb>tb[0]+.3)
            tb,fb=tb[g],fb[g]
            if len(tb)<60: continue
            sg=1.4826*np.median(np.abs(np.diff(fb)-np.median(np.diff(fb))))/1.414
            P.append((s['sector'],tb,fb,max(sg,5e-5)))
    return P
def basis(t,P,e,T0):
    v,r=kepler(2*np.pi*(t-T0)/P,e);w=1/r**3
    w0=1/(1-e)**3
    return np.stack([w,w*np.cos(2*v),w*np.sin(2*v)],1)/w0
def fit(pieces,P,e,T0,deg=2,full=False):
    """joint linear fit; returns (chi2 null, chi2 model, coeffs) with poly projected out"""
    A=np.zeros((3,3));B=np.zeros(3);c0=0;n=0;mods=[]
    for s,t,f,sg in pieces:
        x=(t-t.mean())/(np.ptp(t)/2);V=np.vander(x,deg+1)
        Q,_=np.linalg.qr(V)
        b=basis(t,P,e,T0);b=b-Q@(Q.T@b);y=f-Q@(Q.T@f)
        A+=b.T@b/sg**2;B+=b.T@y/sg**2;c0+=(y@y)/sg**2;n+=len(t)
        if full: mods.append((s,t,y,b,sg))
    A+=np.eye(3)*1e-6*np.trace(A)
    c=np.linalg.solve(A,B);c1=c0-B@c
    return (c0,c1,c,n,mods) if full else (c0,c1,c,n)
def scan(pieces,P,e,T0,n=200):
    ph=np.arange(n)/n-.5
    r=[fit(pieces,P,e,T0+p*P) for p in ph]
    c0=r[0][0];d=np.array([1-x[1]/c0 for x in r])  # fraction of variance explained
    return ph,d,np.array([x[2] for x in r]),c0/r[0][3]
def load(tic,secs,maxn=8):
    if len(secs)>maxn: secs=[secs[i] for i in np.unique(np.linspace(0,len(secs)-1,maxn).astype(int))]
    return lc.load_star(tic,secs,cache='lc')
