# all 2-min sectors: phase-coherent box fit of shallow eclipse per sector, TPF difference image near target
import sys,re,io,numpy as np,requests,warnings;warnings.filterwarnings('ignore')
from astropy.io import fits;from astropy.wcs import WCS
from vet import files
import pandas as pd
from concurrent.futures import ThreadPoolExecutor
b=pd.read_pickle('sample.pkl').set_index('TICID')
def one(a):
    tic,P,t,s,f=a
    base=f"https://stpubdata.s3.amazonaws.com/tess/public/tid/s{s:04d}/{t[:4]}/{t[4:8]}/{t[8:12]}/{t[12:]}/"
    l=fits.open(io.BytesIO(requests.get(base+f,timeout=60).content));d=l[1].data
    h=fits.open(io.BytesIO(requests.get(base+f.replace('_lc.fits','_tp.fits'),timeout=100).content));tp=h[1].data;w=WCS(h[2].header)
    T=np.asarray(d['TIME'],float);y=np.asarray(d['PDCSAP_FLUX'],float);g=np.isfinite(T)&np.isfinite(y)&(d['QUALITY']==0);y=y/np.nanmedian(y);t0=T[g][0]
    k=np.floor((T-t0)/.25);yy=y.copy()
    best=None
    for p in np.linspace(P*.9965,P*1.0035,141):
        ph=(T-t0)/p%1;xg=ph[g];A=np.column_stack([np.ones(g.sum())]+[q(2*np.pi*n*xg) for n in(1,2) for q in(np.sin,np.cos)])
        c=np.linalg.lstsq(A,y[g],rcond=None)[0];e=y[g]-A@c
        e=np.clip(e,-6*e.std(),4*e.std());nb=int(p*1440/3);m=np.bincount((xg*nb).astype(int),e,nb)/np.maximum(1,np.bincount((xg*nb).astype(int),minlength=nb));m3=(m+np.roll(m,1)+np.roll(m,-1))/3;j=m3.argmin()
        if best is None or m3[j]<best[0]:best=(m3[j],p,(j+.5)/nb,c)
    p=best[1];x=((T-t0)/p-best[2]+.5)%1-.5;M=x*p*1440
    inn=g&(abs(M)<4);out=g&(abs(M)>14)&(abs(M)<30)
    dep=y[out].mean()-y[inn].mean();err=y[out].std()*np.sqrt(1/inn.sum()+1/out.sum())
    od=np.round((T-t0)/p-best[2]).astype(float)%2;dd=[y[out].mean()-y[inn&(od==q)].mean() for q in(0,1)]
    n=min(len(T),len(tp));fl=tp['FLUX'][:n];i2=inn[:n];o2=out[:n]
    D=np.nanmean(fl[o2],0)-np.nanmean(fl[i2],0);E=np.sqrt(np.nanvar(fl[o2],0)*(1/i2.sum()+1/o2.sum()))
    tx,ty=w.all_world2pix(*b.loc[tic,['RA_ICRS','DE_ICRS']],0);Y,X=np.mgrid[:D.shape[0],:D.shape[1]]
    D=np.where(np.isfinite(D),D,0);W2=np.where(np.isfinite(E)&(E>0),1/E**2,0)
    # PRF-like gaussian position fit
    bb=None
    for cx in np.arange(tx-3.5,tx+3.6,.1):
        for cy in np.arange(ty-3.5,ty+3.6,.1):
            G=np.exp(-((X-cx)**2+(Y-cy)**2)/2/.75**2);aa=(W2*D*G).sum()/(W2*G*G).sum();q=(aa>0)*aa*aa*(W2*G*G).sum()
            if bb is None or q>bb[0]:bb=(q,cx,cy,aa)
    G=np.exp(-((X-tx)**2+(Y-ty)**2)/2/.75**2);aa=(W2*D*G).sum()/(W2*G*G).sum();q0=aa*aa*(W2*G*G).sum()
    F=np.nanmean(fl[o2],0)
    return dict(tic=tic,s=s,P=p,t0=t0+best[2]*p,depth=dep,err=err,even=dd[0],odd=dd[1],a1=np.hypot(*best[3][1:3]),a2=np.hypot(*best[3][3:5]),dx_px=bb[1]-tx,dy_px=bb[2]-ty,sn_diff=np.sqrt(bb[0]),dchi2_target=bb[0]-q0,crowd=l[1].header['CROWDSAP'],nin=inn.sum())
if __name__=='__main__':
    L=[];nm=int(sys.argv[2])
    for z in sys.argv[3:]:
        t,P=z.split(',');tt,F=files(int(t))
        if len(F)>nm:F=[F[i] for i in np.unique(np.linspace(0,len(F)-1,nm).round().astype(int))]
        L+=[(int(t),float(P),tt,s,f) for s,f in F]
    R=[]
    def sf(a):
        try:return one(a)
        except Exception as e:print('ERR',a[0],a[3],repr(e)[:120]);return None
    with ThreadPoolExecutor(3) as p:R=[r for r in p.map(sf,L) if r]
    q=pd.DataFrame(R);q.to_csv(sys.argv[1],index=False);print(q.round(5).to_string())
