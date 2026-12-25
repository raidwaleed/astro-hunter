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
pts=[(2458931.0321316784,237.03713682497687,-8.68210985540092,.25,.25,'W84'),(2458933.102317778,237.0234764174157,-8.672966069566431,.25,.25,'W84'),(2459338.916475984,237.59492335773407,-8.658021555521232,.25,.25,'W84')]
F=fit(rows+pts);Y=cl(F,200,infl=False);st=[]
for k in [k for k in range(N) if day[k]=='2022-06-22']:
    O_,t_=obspos(np.array([t[k]]),'W84');q=np.array([[v[0] for v in predict(x,F['ep'],O_,t_)] for x in Y]);r,d=q[0,:2];fn=f'dl/ew/s{z.observationID[k]}.fits'
    if k==[k for k in range(N) if day[k]=='2022-06-22'][0]: print('pred',r,d,'sig"',q[:,0].std()*3600,q[:,1].std()*3600)
    for idn in (f'cadc:CFHT/{z.observationID[k]}p.fits.fz',):
        for _ in range(2):
            try:
                R=requests.get('https://ws.cadc-ccda.hia-iha.nrc-cnrc.gc.ca/caom2ops/sync',params={'ID':idn,'POS':f'CIRCLE {r} {d} 0.012'},timeout=25);print(z.observationID[k],R.status_code,len(R.content),R.text[:100] if len(R.content)<5000 else '')
                if len(R.content)>20000: open(fn,'wb').write(R.content);break
            except Exception as e: print(str(e)[:60])
    if os.path.exists(fn):
        for h in fits.open(fn)[1:]:
            if h.data is None or min(h.data.shape)<100: continue
            im=h.data.astype(float);im-=np.nanmedian(im);sg=gaussian_filter(np.nan_to_num(im),1.7);n=1.4826*np.median(abs(sg-np.median(sg)));g_=np.arange(-20,20.1,.186);gx,gy=np.meshgrid(g_,g_);x,y=WCS(h.header).all_world2pix((r+gx/3600/c0).ravel(),(d+gy/3600).ravel(),0);st.append(map_coordinates(sg/n,[y,x],order=1).reshape(gx.shape))
if st:
    m=np.mean(st,0)*np.sqrt(len(st));k=np.hypot(gx,gy)<1.5;i=np.unravel_index(np.where(k,m,-9).argmax(),m.shape);print('frames',len(st),'S/N at pred within 1.5":',m[i].round(2),'off',gx[i].round(2),gy[i].round(2),'each',[s[i].round(1) for s in st])
    b=[np.max(m[np.hypot(gx-a_,gy-b_)<1.5]) for a_ in np.arange(-18,18.1,3) for b_ in np.arange(-18,18.1,3) if np.hypot(a_,b_)>3];print('control apertures: frac >= ',np.mean(np.array(b)>=m[i]),'median',np.median(b))
