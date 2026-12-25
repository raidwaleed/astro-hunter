# vet.py tic period t0? : fold per sector, SAP & PDCSAP, centroid shift in dip, odd/even
import sys,re,io,glob,numpy as np,requests
from astropy.io import fits
import matplotlib;matplotlib.use('Agg');import matplotlib.pyplot as plt
def files(t):
    t=f'{int(t):016d}';F=[]
    for g in sorted(glob.glob('dl/curl/*.txt')):
        for f in open(g).read().split():
            if t in f and 'fast' not in f:F.append((int(re.search(r's(\d{4})-',f)[1]),f))
    return t,sorted(F)
def fetch(tic,nmax=6):
    t,F=files(tic);O=[]
    if len(F)>nmax:F=[F[i] for i in np.unique(np.linspace(0,len(F)-1,nmax).round().astype(int))]
    for s,f in F:
        u=f"https://stpubdata.s3.amazonaws.com/tess/public/tid/s{s:04d}/{t[:4]}/{t[4:8]}/{t[8:12]}/{t[12:]}/{f}"
        b=requests.get(u,timeout=60).content;h=fits.open(io.BytesIO(b));d=h[1].data
        g=((d['QUALITY']&0b1010111111)==0)&np.isfinite(d['PDCSAP_FLUX'])
        O.append(dict(s=s,t=d['TIME'][g].astype(float),p=d['PDCSAP_FLUX'][g].astype(float),r=d['SAP_FLUX'][g].astype(float),bk=d['SAP_BKG'][g].astype(float),cx=d['MOM_CENTR1'][g].astype(float),cy=d['MOM_CENTR2'][g].astype(float),crowd=h[1].header['CROWDSAP'],ff=h[1].header['FLFRCSAP'],np_=(h[2].data&2>0).sum()))
    return O
def plot(tic,P,name=None,t0=0,nb=100):
    O=fetch(tic);fig,ax=plt.subplots(1,len(O),figsize=(4*len(O),3.2),squeeze=False)
    for a,o in zip(ax[0],O):
        x=((o['t']-t0)/P)%1;i=(x*nb).astype(int)
        for k,c in(('p','k'),('r','r')):
            y=o[k]/np.median(o[k]);a.plot(np.arange(nb)/nb,[np.median(y[i==j]) if (i==j).any() else np.nan for j in range(nb)],c+'.-',ms=3,lw=.6)
        a.set_title(f"{tic} s{o['s']} P={P:.5f} cr={o['crowd']:.2f}",fontsize=8)
    fig.tight_layout();fig.savefig(name or f'v_{tic}.png',dpi=60);return O
if __name__=='__main__':plot(int(sys.argv[1]),float(sys.argv[2]))
