import numpy as np,pandas as pd,sys,time
from astropy.coordinates import SkyCoord,EarthLocation; from astropy.time import Time; from astropy.timeseries import LombScargle
t0=time.time(); rng=np.random.default_rng(1); ra,dec=302.89939,-2.22795
d=pd.read_csv('raw/target.csv'); d=d[d.catflags<32768]
c=SkyCoord(ra,dec,unit='deg'); loc=EarthLocation.from_geodetic(-116.8650,33.3563,1712)
t=Time(d.mjd.values+d.exptime.values/2/86400,format='mjd',scale='utc',location=loc)
d['t']=(t.tdb+t.light_travel_time(c,ephemeris='builtin')).mjd
P=[]
for f,g in d.groupby('filtercode'):
    y=g.mag-g.mag.median(); s=1.4826*np.median(abs(y)); g=g.assign(y=y,e=np.hypot(g.magerr,0.02))[abs(y)<5*s]; P.append(g); print(f,len(g),'median mag',round(g.mag.median(),2),'scatter',round(s,3))
d=pd.concat(P); print('points',len(d),'span d',round(np.ptp(d.t)))
def resid(d,po):
    o=[]
    for f,g in d.groupby('filtercode'):
        X=[np.ones(len(g))]
        for k in (1,2,3): X+=[np.cos(2*np.pi*k*g.t.values/po),np.sin(2*np.pi*k*g.t.values/po)]
        X=np.array(X).T; w=1/g.e.values; b=np.linalg.lstsq(X*w[:,None],g.y.values*w,rcond=None)[0]; o.append(g.assign(r=g.y.values-X@b))
    return pd.concat(o)
def peri(t,y,e,lo,hi):
    df=1/(4*np.ptp(t)); n=int((hi-lo)/df); f=lo+df*np.arange(n); return f,LombScargle(t,y,e).power(f,method='fast',assume_regular_frequency=True)
f,p=peri(d.t.values,d.y.values,d.e.values,1.5,40); i=p.argmax(); print('orbit peak: P h',24/f[i],'power',p[i].round(3)); po=1/f[i]
if len(sys.argv)>1: po=float(sys.argv[1])/24
r=resid(d,po)
f,p=peri(r.t.values,r.r.values,r.e.values,20,800); i=p.argmax(); print('blind 108 s-72 min: P s',86400/f[i],'power',p[i].round(3),'nfreq',len(f),'t',round(time.time()-t0),flush=True); f0=f[i]
fam=np.array([f0*h+n*1.0027379+k/po+m/29.53 for h in (.5,1,2) for n in range(-8,9) for k in range(-4,5) for m in range(-2,3)])
nx=None
for j in np.argsort(p)[::-1][:400000]:
    if np.min(abs(fam-f[j]))>0.03: nx=j; break
print('next unrelated:',None if nx is None else (round(86400/f[nx],3),p[nx].round(3)),'t',round(time.time()-t0),flush=True)
for lab,g in list(r.groupby('filtercode'))+[('half1',r[r.t<r.t.median()]),('half2',r[r.t>=r.t.median()])]:
    if len(g)<40: continue
    ff,pp=peri(g.t.values,g.r.values,g.e.values,f0-3,f0+3); k=pp.argmax(); print(lab,len(g),'best near: P s',round(86400/ff[k],4),'power',pp[k].round(3),'at f0',LombScargle(g.t.values,g.r.values,g.e.values).power(f0).round(3))
m=[]
for _ in range(4):
    y=r.r.values.copy(); 
    for fl in r.filtercode.unique(): 
        s=(r.filtercode==fl).values; y[s]=rng.permutation(y[s])
    m.append(peri(r.t.values,y,r.e.values,20,800)[1].max())
print('scrambled max',np.round(m,3)); ph=(r.t*f0)%1; print('profile mmag',[round(1e3*r.r[(ph*10).astype(int)==k].mean()) for k in range(10)],'t',round(time.time()-t0))
