from ph import *
from d2 import clean,P0,T0
from scipy.optimize import least_squares
from astropy.wcs import WCS
# per-pixel transit amplitude (flux deficit) image per sector, then fit PSF location; bootstrap with fake phases for errors
RA,DE=80.04421,-50.61488
stars={'A+B':(0,0),'G16.9@4.6':None,'C 12.7':None,'G12.3 47':None}
import pandas as pd
nb=pd.read_csv('nb_D.csv')
sel={'A':4772544432132063616,'G16.9':4772544225974050688,'C':4772544436428717952,'G12.3':4772544436428717184}
def defimg(t,F,off):
    ph=(t-T0-off+P0/2)%P0-P0/2; i=abs(ph)<1.2/48; n=np.round((t-T0-off)/P0)
    img=[];w=[]
    for k in np.unique(n[i]):
        a=(n==k)&i; o=(n==k)&(abs(ph)>1.6/24)&(abs(ph)<5/24)
        if a.sum()<1 or (o&(ph<0)).sum()<3 or (o&(ph>0)).sum()<3: continue
        X=np.c_[np.ones(o.sum()),ph[o]]; c=np.linalg.lstsq(X,F[o].reshape(o.sum(),-1),rcond=None)[0]
        pred=np.c_[np.ones(a.sum()),ph[a]]@c; d=(pred-F[a].reshape(a.sum(),-1)).mean(0).reshape(F.shape[1:]); img.append(d)
    return np.array(img)
off=np.arange(.25,3.72,.12); S=[];E=[];tot=[]
sep=[]
for s in (4,5,6,31,32,33,64,67,87,94,98):
    t,F,x,y,h=load(f'cut/D_{s}.fits',RA,DE)
    if len(t)<100: print('skip',s); continue
    f,bg,*_=phot(F,x,y); g=bg<np.quantile(bg,.93); t,F=t[g],F[g]
    ny,nx=F.shape[1:]; b=np.hypot(*(np.mgrid[:ny,:nx]-np.array([y,x])[:,None,None]))>4.2; F=F-np.median(F[:,b],axis=1)[:,None,None]
    w=WCS(h[2].header)
    # PRF from data: model gaussian width fit on target's direct image
    pos={k:w.all_world2pix(*nb[nb.source_id==v][['ra','dec']].values[0],0) for k,v in sel.items()}
    im=np.median(F,0); Y,X=np.mgrid[:ny,:nx]
    from scipy.special import erf
    def psf(x0,y0,sg): 
        q=lambda c,z:.5*(erf((c+.5-z)/sg/2**.5)-erf((c-.5-z)/sg/2**.5)); return q(X,x0)*q(Y,y0)
    near=np.hypot(X-x,Y-y)<3.5
    r=least_squares(lambda p:((p[3]*psf(p[0],p[1],p[2])+p[4]*psf(pos['G12.3'][0]+p[0]-x,pos['G12.3'][1]+p[1]-y,p[2]))-im)[near],[x,y,.8,im.max()*3,im.max()*3]); dx,dy=r.x[0]-x,r.x[1]-y;sg=r.x[2]; f0=r.x[3]
    D=defimg(t,F,0); N=[defimg(t,F,o).mean(0) for o in off]
    if len(D)<2: print(s,'few');continue
    Dm=D.mean(0); var=np.var(N,0)+1e-9
    def fit(I):  # chi2 for each star position
        out={}
        for k,(a,b_) in pos.items():
            m=psf(a+dx,b_+dy,sg); A=(I*m/var)[near].sum()/(m*m/var)[near].sum(); out[k]=(A/f0,(((I-A*m)**2/var)[near]).sum())
        return out
    o=fit(Dm); print(s,len(D),'sg %.2f'%sg,{k:(round(v[0]*1e6),round(v[1],1)) for k,v in o.items()},flush=True)
    # sky-offset frame grid
    cd=np.linalg.inv(np.array([[ (w.all_world2pix(RA+1/3600/np.cos(np.radians(DE)),DE,0)[j]-w.all_world2pix(RA,DE,0)[j]) , (w.all_world2pix(RA,DE+1/3600,0)[j]-w.all_world2pix(RA,DE,0)[j])] for j in (0,1)])); M=np.linalg.inv(cd)
    g_=np.arange(-40,41,2.); C=np.zeros((len(g_),len(g_)))
    def grid(I):
        C=np.zeros((len(g_),)*2)
        for i,e in enumerate(g_):
            for j,n in enumerate(g_):
                px,py=M@[e,n]; m=psf(x+px+dx,y+py+dy,sg); C[i,j]=-((I*m/var)[near].sum())**2/(m*m/var)[near].sum()
        return C
    S.append(grid(Dm)); tot.append([o[k][1] for k in pos])
T=np.sum(S,0); i,j=np.unravel_index(T.argmin(),T.shape); print('best offset E,N',g_[i],g_[j],'dchi2 at 0,0:',T[20,20]-T.min())
print('1-sig region E',g_[(T-T.min()<1).any(1)][[0,-1]],'N',g_[(T-T.min()<1).any(0)][[0,-1]],'; 3-sig (11.8) E',g_[(T-T.min()<11.8).any(1)][[0,-1]],'N',g_[(T-T.min()<11.8).any(0)][[0,-1]])
tt=np.sum(tot,0); print('sum chi2 per star',dict(zip(sel,np.round(tt-tt.min(),1))))
for k,v in sel.items():
    r=nb[nb.source_id==v].iloc[0]; print(k,'offset E %.1f N %.1f'%((r.ra-RA)*np.cos(np.radians(DE))*3600,(r.dec-DE)*3600))
