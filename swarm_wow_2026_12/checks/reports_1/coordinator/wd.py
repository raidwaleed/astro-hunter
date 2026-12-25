import numpy as np,glob,os,warnings; warnings.filterwarnings('ignore')
from astropy.io import fits
from scipy.ndimage import gaussian_filter1d
D='../L9D/'
L=(4861.3,4340.5,4101.7); g_=np.arange(4000,5000,1.)
md={}
for f in glob.glob(D+'mod/*.npy'):
    T,g=map(float,os.path.basename(f)[:-4].split('_'))
    if 14000<=T<=35000 and 7.5<=g<=9:
        m=np.load(f); m=m[np.argsort(m[:,0])]; md[T,g]=gaussian_filter1d(np.interp(g_,m[:,0],m[:,1]),1.0)
def lines(w,f,iv,rv):
    r=[]
    for l in L:
        lo,hi=(l-95,l+95) if l>4200 else (l-65,l+80)
        k=(g_>lo)&(g_<hi); x=g_[k]*(1+rv/299792.); 
        F=np.interp(x,w,f); e=1/np.sqrt(np.interp(x,w,iv)+1e-9)
        d=np.minimum(abs(g_[k]-lo),abs(g_[k]-hi))<12; p=np.polyfit(g_[k][d]-l,F[d],1); c=np.polyval(p,g_[k]-l)
        r.append((F/c,e/c))
    return np.concatenate([a for a,b in r]),np.concatenate([b for a,b in r])
one=np.ones_like(g_); MM={k:lines(g_,v,one,0)[0] for k,v in md.items()}
rows=[l.split() for l in open(D+'mr/Table_DA') if len(l.split())>40]
hd=[l for l in open(D+'mr/Table_DA') if 'log g' in l][0].replace('log g','logg').split(); 
def f(x):
    try: return float(x)
    except: return np.nan
A=np.array([[f(x) for x in r] for r in rows if r[0].endswith('.') and len(r)==len(hd)]); A=A[np.isfinite(A[:,0])]; print(hd[-8:],A.shape)
gi=hd.index('G2') if 'G2' in hd else -1
from scipy.interpolate import griddata
def MG(T,g): return float(griddata(np.c_[np.log10(A[:,0])*5,A[:,1]],A[:,iG],[(5*np.log10(T),g)])[0])
iG=[i for i,h in enumerate(hd) if h=='G2'][0]; print('row',A.shape[1],'hdr',len(hd),'example',A[(A[:,0]==25000)&(A[:,1]==8)][:, [0,1,2,iG]])
S={'J1608':('spec-1730-53498-0199.fits',5.60986+.03,16.90226,.05),'J1142':('spec-*.fits',6.38687+.03,16.8293,.03),'J1700':('spec-*.fits',5.43243+.03,16.73415,.05)}
P={'J1700':(255.1247,42.4147),'J1608':(242.1627,7.7618),'J1142':(175.5913,22.0293)}

def fit(fn):
    h=fits.open(fn); d=h[1].data; w=10**d['loglam']; sols={}
    for rv in range(0,241,15):
        o,e=lines(w,d['flux'].astype(float),d['ivar'].astype(float),rv)
        for k,m in MM.items():
            c=(((o-m)/e)**2).sum()
            if c<sols.get(k,(1e99,))[0]: sols[k]=(c,rv)
    gs=sorted({k[1] for k in MM}); cg=np.array([min(sols[k][0] for k in sols if k[1]==g) for g in gs]); j=min(max(np.argmin(cg),1),len(gs)-2)
    p=np.polyfit(gs[j-1:j+2],cg[j-1:j+2],2); lg=-p[1]/2/p[0]; k=min(sols,key=lambda a:sols[a][0])
    return k[0],lg,sols[k][1],sols[k][0],min(cg[np.array(gs)<=8.0])-sols[k][0]
import pandas as pd
c=pd.read_csv(D+'ctl_out.csv'); R=[]
for _,r in c.iterrows():
    fs=glob.glob(D+'*/*%s*.fits'%r.n)
    if fs and 15000<r.TK<30000: T,l,rv,x,dd=fit(fs[0]); R.append((r.gK,l-r.gK,rv,T-r.TK))
R=np.array(R); off=np.median(R[:,1]); sd=1.48*np.median(abs(R[:,1]-off)); print('controls',len(R),'my logg minus Kepler: median %.3f scatter %.3f'%(off,sd),'median rv %.0f dT %.0f'%(np.median(R[:,2]),np.median(R[:,3])))
hi=R[:,0]>8.35; print('  high-gravity controls',hi.sum(),'median offset %.3f'%np.median(R[hi,1]) if hi.any() else '')
for fn in sorted(glob.glob(D+'sp/*.fits')):
    h=fits.open(fn); ra,de=h[0].header['PLUG_RA'],h[0].header['PLUG_DEC']
    n=min(P,key=lambda k:np.hypot(P[k][0]-ra,P[k][1]-de)); T,l,rv,x,dd=fit(fn); l2=l-off
    plx,G=S[n][1:3]; obs=G+5*np.log10(plx/100)
    print(n,os.path.basename(fn),'T %d logg raw %.2f calibrated %.2f+-%.2f rv %d; logg<=8.0 worse by %.0f; M_G obs %.2f model %.2f: too bright by %.2f'%(T,l,l2,sd,rv,dd,obs,MG(T,l2),MG(T,l2)-obs))
