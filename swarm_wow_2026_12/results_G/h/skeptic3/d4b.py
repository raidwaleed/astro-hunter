# injection-calibrated centroid: inject transit at star A or at G16.9 at fake phases, compare chi2(A)-chi2(G16.9)
exec(open('d3.py').read().split("off=np.arange")[0])
from scipy.special import erf
off=np.arange(.2,3.77,.08); rng=np.random.default_rng(1)
import sys
tab=[]
SS=(4,5,6,31,32,33,64,67,87,94,98)
for s in SS:
    t,F,x,y,h=load(f'cut/D_{s}.fits',RA,DE)
    if len(t)<100: 
        d=h[1].data; print('skip',s); continue
    f,bg,*_=phot(F,x,y); g=bg<np.quantile(bg,.93); t,F=t[g],F[g]
    ny,nx=F.shape[1:]; b=np.hypot(*(np.mgrid[:ny,:nx]-np.array([y,x])[:,None,None]))>4.2; F=F-np.median(F[:,b],axis=1)[:,None,None]
    w=WCS(h[2].header); pos={k:w.all_world2pix(*nb[nb.source_id==v][['ra','dec']].values[0],0) for k,v in sel.items()}
    im=np.median(F,0); Y,X=np.mgrid[:ny,:nx]
    def psf(x0,y0,sg): 
        q=lambda c,z:.5*(erf((c+.5-z)/sg/2**.5)-erf((c-.5-z)/sg/2**.5)); return q(X,x0)*q(Y,y0)
    near=np.hypot(X-x,Y-y)<3.5
    r=least_squares(lambda p:((p[3]*psf(p[0],p[1],p[2])+p[4]*psf(pos['G12.3'][0]+p[0]-x,pos['G12.3'][1]+p[1]-y,p[2]))-im)[near],[x,y,.8,im.max()*3,im.max()*3]); dx,dy=r.x[0]-x,r.x[1]-y;sg=r.x[2]; f0=r.x[3]
    D=defimg(t,F,0).mean(0); N=np.array([defimg(t,F,o).mean(0) for o in off]); 
    v=N[:,near]; cov=np.cov(v.T); cov+=np.eye(len(cov))*np.trace(cov)/len(cov)*.05; iC=np.diag(1/v.var(0))
    P={k:psf(a+dx,b_+dy,sg)[near] for k,(a,b_) in pos.items()}
    # data model: the target's own image minus G12.3 as PRF alternative for A
    tab.append((s,D[near],v,iC,P,f0)); 
    A={k:(m@iC@D[near])/(m@iC@m)/f0*1e6 for k,m in P.items()}; print(s,{k:round(a) for k,a in A.items()},'err %.0f'%(1e6/np.sqrt(P['A']@iC@P['A'])/f0),flush=True)
def stat(imgs):  # joint amplitude (ppm of target flux) across sectors, chi2 per star
    out={}
    for k in sel:
        num=sum(P[k]*f0@iC@I for (s,_,_,iC,P,f0),I in zip(tab,imgs)); den=sum((P[k]*f0)@iC@(P[k]*f0) for (s,_,_,iC,P,f0) in tab); out[k]=(num/den*1e6,-num**2/den)
    return out
for excl in ((),(94,)):
    full=tab; tab=[q for q in tab if q[0] not in excl]
    o=stat([q[1] for q in tab]); c0=min(v[1] for v in o.values()); print('excl',excl,{k:(round(v[0]),round(v[1]-c0,1)) for k,v in o.items()})
    dA=o['A'][1]-o['G16.9'][1]; 
    for host in ('A','G16.9','C'):
        amp=o[host][0]/1e6; ds=[]
        for _ in range(1500):
            q=stat([v[rng.integers(len(v))]+amp*f0*P[host] for (s,_,v,iC,P,f0) in tab]); ds.append(q['A'][1]-q['G16.9'][1])
        ds=np.array(ds); print('  inject on',host,'chi2(A)-chi2(G16.9): median %.1f 5-95%% %.1f..%.1f ; observed %.1f ; frac >= obs %.4f'%(np.median(ds),*np.quantile(ds,[.05,.95]),dA,(ds>=dA).mean()))
    tab=full
