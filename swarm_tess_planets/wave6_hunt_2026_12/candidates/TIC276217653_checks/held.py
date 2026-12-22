"""Held-out test: own photometry from full-frame cutouts at a FIXED ephemeris.
   tic ra dec p t0 dur_d sectors   (one sector per call is fine)"""
import sys,os,numpy as np
W='/home/user/astro-hunter/swarm_tess_planets/wave6_hunt_2026_12';R='/home/user/astro-hunter'
sys.path[:0]=[R,W,R+'/swarm_tess_planets/wave3_multisector_tce']
import multisector_tce_rescue as H
from discovery_pipeline.common import eb_guards as eb
tic=int(sys.argv[1]);ra,de,P,T0,D=map(float,sys.argv[2:7]);S=[int(x) for x in sys.argv[7].split(',')]
rng=np.random.default_rng(1)
def bi(t,f,w,m):
    o=np.full(len(f),np.nan)
    for i in range(len(f)):
        k=np.abs(t-t[i])<w/2;k&=m
        if k.sum()<8:continue
        x=f[k];c=np.median(x)
        for _ in range(4):
            s=1.4826*np.median(abs(x-np.median(x)))+1e-12;u=(x-c)/(6*s);g=abs(u)<1;q=(1-u[g]**2)**2;c=(x[g]*q).sum()/q.sum()
        o[i]=c
    return o
def dep(t,r,t0,cad):
    h=(t-t0+P/2)%P-P/2;a=abs(h)<(D/2-cad/4);b=(abs(h)>D*.75)&(abs(h)<D*3)
    if a.sum()<3 or b.sum()<6:return np.nan,0
    return -(np.mean(r[a])-np.median(r[b]))*1e6,a.sum()
for s in S:
    t,cube,wcs=H._read_ffi_cutout(H.make_session(),ra,de,s)
    ok=np.isfinite(t)&np.isfinite(cube).all((1,2));t=t[ok];c=cube[ok].astype(float);n,ny,nx=c.shape;cad=np.median(np.diff(t))
    med=np.median(c,0);x,y=[float(v) for v in wcs.all_world2pix([[ra,de]],0)[0]]
    yy,xx=np.mgrid[:ny,:nx];rad=np.hypot(xx-x,yy-y);dark=(med<np.percentile(med,25))&(rad>3)
    bg=np.median(c[:,dark],1);c2=c-bg[:,None,None];ap=rad<1.15
    # stamps of background+jitter vectors from pixels well off target
    out=(rad>3.5);X=c2[:,out];X=X/np.median(abs(X-np.median(X,0)),0).clip(1e-3);X=X-np.median(X,0);U,_,_=np.linalg.svd(X-X.mean(0),full_matrices=False)
    f=c2[:,ap].sum(1);nb=bg-np.median(bg);good=(abs(nb)<np.percentile(abs(nb),88));f0=np.median(f[good]);h=(t-T0+P/2)%P-P/2;it=abs(h)<D*.65
    A=np.c_[np.ones(n),U[:,:4],nb];m=good&~it
    co=np.linalg.lstsq(A[m],f[m]/f0,rcond=None)[0];g=f/f0-(A@co)+1
    tr=bi(t,g,1.0,good&~it);
    q=good&np.isfinite(tr);tt=t[q];r=g[q]/tr[q]-1;sd=1.4826*np.median(abs(r-np.median(r)));k=r<4*sd;tt,r=tt[k],r[k]
    d,nn=dep(tt,r,T0,cad);ph=np.array([dep(tt,r,T0+z,cad)[0] for z in np.linspace(D*1.2,P-D*1.2,400)]);ph=ph[np.isfinite(ph)];e=1.4826*np.median(abs(ph-np.median(ph)))
    off=[(round(z*24,2),round(dep(tt,r,T0+z,cad)[0])) for z in np.arange(-.08,.081,.02)]
    ev=[]
    for i in np.unique(np.round((tt-T0)/P)):
        z=abs(tt-T0-i*P)<(D/2-cad/4)
        if z.sum()>=max(1,int(.03/cad)):ev.append('%.2f:%.0f'%(T0+i*P,-1e6*r[z].mean()))
    # crowding: Gaia light in the aperture is mostly the target if the field is empty; quoted raw
    print(f'S{s} cad {cad*1440:.0f} min, n {len(tt)}, sd {sd*1e6:.0f}, flux {f0:.0f}, depth {d:.0f} +- {e:.0f} ppm = {d/e:.1f} sigma ({nn} pts); random phases deeper: {(ph>=d).mean():.3f}\n   shift(h):depth {off}\n   events {ev}',flush=True)
