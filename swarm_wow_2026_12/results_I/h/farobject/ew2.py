import pandas as pd,requests,io,os,numpy as np,warnings,sys;warnings.filterwarnings('ignore')
from fit import *
from astropy.io import fits;from astropy.wcs import WCS;from scipy.ndimage import gaussian_filter,map_coordinates
from concurrent.futures import ThreadPoolExecutor
z=pd.read_csv('cadc_2026EW147.csv');z=z[(z.instrument_name=='MegaPrime')&(z.cl==2)&(z.b=='gri.MP9605')].drop_duplicates('observationID').reset_index(drop=True)
rows=load('2026 EW147');f=fit(rows);X=cl(f,400,infl=False)
t=np.array([Time(s).jd for s in z.iso])+20/86400;O,tt=obspos(t,'W84');P=np.array([np.array(predict(x,f['ep'],O,tt)) for x in X])
def g(k):
    fn=f'dl/ew/{z.observationID[k]}.fits'
    if not os.path.exists(fn):
        r,d=P[0,0,k],P[0,1,k];hw=.055
        for _ in range(3):
            try:
                q=requests.get('https://ws.cadc-ccda.hia-iha.nrc-cnrc.gc.ca/caom2ops/sync',params={'ID':f'cadc:CFHT/{z.observationID[k]}p.fits.fz','POS':f'POLYGON {r-hw} {d-.02} {r-hw} {d+.02} {r+hw} {d+.02} {r+hw} {d-.02}'},timeout=25)
                if q.ok and len(q.content)>20000: open(fn,'wb').write(q.content);break
            except Exception: pass
with ThreadPoolExecutor(4) as ex: list(ex.map(g,range(len(z))))
PX=.186;c0=np.cos(np.radians(P[0,1,0]));S=np.arange(-170,170,.186);C=np.arange(-6,6.1,.186);G,Cc=np.meshgrid(S,C);N=len(z)
# rotate to track: along = clone displacement direction, per epoch

from astropy.table import Table;from scipy.spatial import cKDTree
LS={}
for lab,(r,d) in {'a':(P[0,0,0],P[0,1,0]),'b':(P[0,0,6],P[0,1,6]),'c':(P[0,0,-1],P[0,1,-1])}.items():
    fn=f'dl/ew_ls_{lab}.fits'
    if not os.path.exists(fn):
        q=requests.get(f'https://www.legacysurvey.org/viewer/ls-dr10/cat.fits?ralo={r-.07}&rahi={r+.07}&declo={d-.03}&dechi={d+.03}',timeout=40);open(fn,'wb').write(q.content)
    T_=Table.read(fn);fl=np.array(T_['flux_r']);LS[lab]=(np.array(T_['ra']),np.array(T_['dec']),np.where(fl>30,3.5,np.where(fl>5,2.4,1.5)));print('LS',lab,len(T_))
RA=np.concatenate([v[0] for v in LS.values()]);DE=np.concatenate([v[1] for v in LS.values()]);RR=np.concatenate([v[2] for v in LS.values()]);KT=cKDTree(np.c_[RA*c0,DE])
def cube(j,shift=(0,0)):
    out=np.full(G.shape,np.nan);p=P[:,:,j];dx=(p[:,0]-p[0,0])*c0*3600;dy=(p[:,1]-p[0,1])*3600;s1=(P[:,0,0]-P[0,0,0])*c0*3600
    kx=np.polyfit(s1,dx,1)[0];ky=np.polyfit(s1,dy,1)[0]
    ra=p[0,0]+(kx*G+shift[0])/3600/c0;de=p[0,1]+(ky*G+Cc+shift[1])/3600
    fn=f'dl/ew/{z.observationID[j]}.fits'
    if not os.path.exists(fn): return out
    for h in fits.open(fn)[1:]:
        if h.data is None or min(h.data.shape)<40: continue
        im=h.data.astype(float);im=im-np.nanmedian(im);sg=gaussian_filter(np.nan_to_num(im),1.7);n=1.4826*np.median(abs(sg-np.median(sg)));x,y=WCS(h.header).all_world2pix(ra.ravel(),de.ravel(),0)
        v=map_coordinates(sg/n,[y,x],order=1,cval=np.nan).reshape(G.shape);out=np.where(np.isfinite(v),v,out)
    d_,i_=KT.query(np.c_[ra.ravel()*c0,de.ravel()]);out[((d_*3600)<RR[i_]).reshape(G.shape)]=np.nan
    return out
day=np.array([s[:10] for s in z.iso]);print(dict(zip(*np.unique(day,return_counts=True))),'files',len(os.listdir('dl/ew')))
def run(shifts):
    A=np.array([cube(j,shifts[day[j]]) for j in range(N)]);Q=[]
    for d in np.unique(day):
        k=day==d;m=np.nanmean(A[k],0)*np.sqrt(k.sum());Q.append(m)
    Q=np.array(Q);B=np.where(np.isfinite(Q),np.clip(Q,-4,8),0);T=np.where(np.isfinite(Q).sum(0)>=2,B.sum(0)/np.sqrt(np.maximum(1,np.isfinite(Q).sum(0))),-9);mn=np.nanmin(np.where(np.isfinite(Q),Q,-9),0);r=[];T2=T.copy()
    for _ in range(3):
        i=np.unravel_index(T2.argmax(),T.shape);r.append((round(T[i],1),round(G[i],1),round(Cc[i],1),Q[(slice(None),)+i].round(1).tolist()));T2[(abs(G-G[i])<3)&(abs(Cc-Cc[i])<3)]=-9
    i=np.unravel_index(mn.argmax(),mn.shape);return r,('min over nights',round(mn[i],1),round(G[i],1),round(Cc[i],1),Q[(slice(None),)+i].round(1).tolist())
D=np.unique(day)[:3];Q=[]
for d in D:
    A=np.array([cube(j) for j in range(N) if day[j]==d]);Q.append(np.nanmean(A,0)*np.sqrt(len(A)))
Q=np.nan_to_num(np.array(Q),nan=-9)
# cross-track prior: rms of clones about track
p=P[:,:,3];dx=(p[:,0]-p[0,0])*c0*3600;dy=(p[:,1]-p[0,1])*3600;print('cross-track clone sigma',(dy-np.polyval(np.polyfit(dx,dy,2),dx)).std().round(2))
m=Q.min(0);i=np.unravel_index(m.argmax(),m.shape);print('ON best min',m[i].round(2),G[i].round(1),Cc[i].round(1),Q[(slice(None),)+i].round(1))
rg=np.random.default_rng(1);v=[]
for k in range(600):
    R=np.array([Q[0]]+[np.roll(q,(rg.integers(0,Q.shape[1]),rg.integers(40,Q.shape[2]-40)),(0,1)) for q in Q[1:]]);v.append(R.min(0).max())
v=np.array(v);print('null min-stat pct 50/90/99',np.percentile(v,[50,90,99]).round(2),'frac>=ON',(v>=m[i]).mean())
s=G[i];c=Cc[i];pts=[]
for d in D:
    j=np.where(day==d)[0][1];p=P[:,:,j];a=(p[:,0]-p[0,0])*c0*3600;b=(p[:,1]-p[0,1])*3600;s1=(P[:,0,0]-P[0,0,0])*c0*3600
    pts.append((t[j],p[0,0]+np.polyfit(s1,a,1)[0]*s/3600/c0,p[0,1]+(np.polyfit(s1,b,1)[0]*s+c)/3600,.25,.25,'W84'))
F=fit(rows+pts);print('chi2',f['chi2'],f['dof'],'->',F['chi2'],F['dof']);A=np.array(rv2el(cl(F,300)[:,:3].T,cl(F,300)[:,3:].T));print(A[:3,0],A[:3].std(1));print(pts)
