# difference image: in-eclipse vs out, per target (first available sector); gives offset of the dimming source from target
import sys,re,io,numpy as np,requests,warnings;warnings.filterwarnings('ignore')
from astropy.io import fits
from astropy.wcs import WCS
from vet import files
from concurrent.futures import ThreadPoolExecutor
import pandas as pd
b=pd.read_pickle('sample.pkl').set_index('TICID')
def run(a):
    tic,P=a;t,F=files(tic);s,f=F[-1]
    base=f"https://stpubdata.s3.amazonaws.com/tess/public/tid/s{s:04d}/{t[:4]}/{t[4:8]}/{t[8:12]}/{t[12:]}/"
    l=fits.open(io.BytesIO(requests.get(base+f,timeout=60).content));d=l[1].data
    r=requests.get(base+f.replace('_lc.fits','_tp.fits'),timeout=120);h=fits.open(io.BytesIO(r.content));tp=h[1].data;w=WCS(h[2].header)
    T=np.asarray(d['TIME'],float);y=np.asarray(d['SAP_FLUX'],float);g=np.isfinite(T)&np.isfinite(y)&(d['QUALITY']==0)
    n=min(len(T),len(tp));g=g[:n];T=T[:n];y=y[:n]
    kn=np.floor((T-np.nanmin(T))/ .5)
    best=None
    for p in P*(1+np.linspace(-.012,.012,241)):
        i=(((T[g]-T[g][0])/p%1)*100).astype(int);m=np.array([np.mean(y[g][i==k]) for k in range(100)]);q=m.min()
        if best is None or q<best[0]:best=(q,p,m.argmin())
    p=best[1];x=((T-T[g][0])/p-(best[2]+.5)/100+.5)%1-.5
    m=np.array([np.median(y[g][(((x[g]+.5)*200).astype(int))==k]) for k in range(200)]);md=np.median(m);dep=md-m.min()
    hw=.5*np.sum(m<md-.5*dep)/200
    cen=(np.arange(200)[m<md-.5*dep].mean()+.5)/200-.5
    x2=(x-cen+.5)%1-.5;inn=g&(abs(x2)<hw*.8);out=g&(abs(x2)>hw*1.8)&(abs(x2)<hw*5)
    fl=tp['FLUX'][:n];I=np.nanmean(fl[inn],0);O=np.nanmean(fl[out],0);D=O-I
    e=np.sqrt(np.nanvar(fl[out],0)*(1/inn.sum()+1/out.sum()))
    D=np.where(np.isfinite(D),D,0);O=np.where(np.isfinite(O),O,0)
    j=np.unravel_index(D.argmax(),D.shape);yy,xx=np.mgrid[:D.shape[0],:D.shape[1]];z=(abs(yy-j[0])<=1)&(abs(xx-j[1])<=1);W=np.clip(D*z,0,None)
    cx,cy=(W*xx).sum()/W.sum(),(W*yy).sum()/W.sum()
    ra,de=w.all_pix2world(cx,cy,0);r0,d0=b.loc[tic,['RA_ICRS','DE_ICRS']];tx,ty=w.all_world2pix(r0,d0,0)
    dx,dy=(ra-r0)*3600*np.cos(np.radians(d0)),(de-d0)*3600
    tot=dep/( h[1].header.get('1CRV5') and 1 or 1)
    Tm=b.Tmag[tic];exp=10**(-.4*(Tm-20.44))*l[1].header['FLFRCSAP']
    return f"{tic} s{s} P={p:.5f} dur_FWHM={2*hw*p*1440:.0f}min SAPdepth={dep/md:.4f} dF={dep:.1f}e/s expected_target_flux_in_ap={exp:.1f} frac={dep/exp:.2f} | diffpeak px({cx:.2f},{cy:.2f}) target({tx:.2f},{ty:.2f}) offset E={dx:+.1f}\" N={dy:+.1f}\" snr={np.nanmax(D/e):.0f} crowd={l[1].header['CROWDSAP']:.2f}"
if __name__=='__main__':
    L=[(int(q.split(',')[0]),float(q.split(',')[1])) for q in sys.argv[1:]]
    def sf(a):
        try:return run(a)
        except Exception as e:return f'{a} ERR {e!r}'
    with ThreadPoolExecutor(3) as p:
        for r in p.map(sf,L):print(r,flush=True)
