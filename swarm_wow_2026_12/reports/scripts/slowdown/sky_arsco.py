# SkyMapper clock check on AR Sco: ZTF-based pulse model (published slowdown) slid in time against SkyMapper short exposures
import pandas as pd,numpy as np,warnings; warnings.filterwarnings('ignore')
from astropy.time import Time; from astropy.coordinates import SkyCoord,EarthLocation; import astropy.units as U
ra,de=245.44706,-22.88645; c=SkyCoord(ra*U.deg,de*U.deg)
def bary(m,loc): t=Time(m,format='mjd',scale='utc',location=loc); return (t.tdb+t.light_travel_time(c,ephemeris='builtin')).mjd
L=[]
for b in 'gr':
    z=pd.read_csv('arsco_%s.csv'%b); z=z[(z.catflags==0)] if 'catflags' in z else z; L.append(pd.DataFrame(dict(t=bary(z.mjd.values+z.exptime.values/2/86400,EarthLocation.from_geodetic(-116.865,33.3558,1712)),m=z.mag.values,e=z.magerr.values,b=b,ex=z.exptime.values)))
z=pd.concat(L,ignore_index=True); T0=58900.; Porb=0.14853528; fo=1/Porb
fb=1/0.0013680458481; fs=fb+fo; fdot=-4.74e-17*86400**2           # spin, beat (cycles/day)
def orb(x): return [g(2*np.pi*k*fo*x) for k in(1,2,3) for g in(np.cos,np.sin)]
def pul(x,ex,dfb): 
    out=[]
    for a,bb in((0,1),(1,0),(0,2),(2,0),(1,1)):      # a*spin + bb*beat
        fr=a*fs+bb*fb; n=a+bb; p=2*np.pi*(fr*x+n*(dfb*x+.5*fdot*x*x)); at=np.sinc((fr)*ex/86400); out+= [at*np.cos(p),at*np.sin(p)]
    return out
x=z.t.values-T0; F=10**(-.4*(z.m.values-15)); s=np.full(len(z),.12)
lev=[(z.b=='g').values*1.,(z.b=='r').values*1.]; O=orb(x); base=[l*o for l in lev for o in [np.ones(len(x))]+O]
def fit(df): M=np.array(base+pul(x,z.ex.values,df)).T; v,*_=np.linalg.lstsq(M,F,rcond=None); r=F-M@v; return (r@r),v
G=np.arange(-.006,.006,1e-5); C=np.array([fit(g)[0] for g in G]); i=C.argmin(); df=G[i]; v=fit(df)[1]; print('ZTF points',len(z),'beat freq offset %.5f c/d, variance left %.3f of %.3f'%(df,C[i]/len(z),np.median(C)/len(z)),'next best',np.sort(C[np.abs(G-df)>.002])[0]/len(z))
q=pd.read_csv('../arch/arp.csv'); q=q[(q['flags']<4)].reset_index(drop=True); f_=q['filter'].values; ex=q.exp_time.values; xs=bary(q.date.values+ex/2/86400,EarthLocation.from_geodetic(149.0614,-31.2722,1165))-T0
Fs=10**(-.4*(q.mag_psf.values-15)); vp=v[14:]; blue=np.isin(f_,list('uvg')); o=np.vstack([np.ones(len(xs)),np.array(orb(xs))])
base_=np.where(blue,v[:7]@o,v[7:14]@o); yrs=xs+T0
def res(tau,m,A=1.):
    mod=base_+A*(vp@np.array(pul(xs+tau/86400,ex,df))); r=np.zeros(len(xs))
    for k in np.unique(f_[m]): j=m&(f_==k); lr=np.log(Fs[j])-np.log(np.clip(mod[j],.05,None)); r[j]=lr-np.median(lr)
    return r[m]
T=np.arange(-59,60,2.)
for nm,m in (('all images',np.ones(len(xs),bool)),('2015 only',(yrs>57000)&(yrs<57400)),('exposures up to 40 s',ex<=40)):
    K=np.array([np.abs(res(t,m)).mean() for t in T]); i=K.argmin(); rng=np.random.default_rng(1)
    bs=[]; idx=np.where(m)[0]; RR=np.array([np.abs(res(t,m)) for t in T])
    for _ in range(400): p=rng.integers(0,len(idx),len(idx)); bs.append(T[RR[:,p].mean(1).argmin()])
    print('%s N=%d: best clock shift %+.0f s, mean misfit %.3f (at zero shift %.3f, typical %.3f); resampled 16-84%%: %+.0f to %+.0f s'%(nm,m.sum(),T[i],K[i],K[np.abs(T).argmin()],np.median(K),*np.percentile(bs,[16,84])))
