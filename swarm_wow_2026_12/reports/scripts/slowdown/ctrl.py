import numpy as np,pandas as pd,sys
from astropy.time import Time; from astropy.coordinates import SkyCoord,EarthLocation
loc=EarthLocation.from_geodetic(-116.8650,33.3563,1712)
def load(fs,ra,de,maxe=.2):
    D=[]
    for q in fs:
        try: D.append(pd.read_csv(q))
        except Exception as x: print(q,x)
    d=pd.concat(D); d=d[(d.catflags<32768)&(d.magerr<maxe)]; T=Time(d.mjd.values+d.exptime.values/2/86400,format='mjd',scale='utc',location=loc)
    d['t']=(T.tdb+T.light_travel_time(SkyCoord(ra,de,unit='deg'),ephemeris='builtin')).mjd; return d
def run(nm,d,f0,Po,extra,fdg,known):
    t=d.t.values; T0=np.round(t.mean()); x=t-T0; y=d.mag.values; sp=np.ptp(x); b=d.oid.values if d.oid.nunique()<12 else d.filtercode.values
    keep=pd.Series(b).map(pd.Series(b).value_counts()).values>25; x,y,b=x[keep],y[keep],b[keep]; e=d.magerr.values[keep]; fc=d.filtercode.values[keep]
    C=[(b==k)*1. for k in np.unique(b)]
    if Po:
        for c in np.unique(fc):
            for h in(1,2,3): C+=[(fc==c)*np.cos(2*np.pi*h*x/Po),(fc==c)*np.sin(2*np.pi*h*x/Po)]
    C=np.array(C); s=np.hypot(e,.05)
    for _ in range(5):
        Q,_r=np.linalg.qr((C/s).T); r=(y/s-Q@(Q.T@(y/s)))*s; k=np.abs(r)<5*1.4826*np.median(np.abs(r)); s=np.hypot(e,np.sqrt(max(np.mean(r[k]**2-e[k]**2),1e-6)))
    x,y,s,C=x[k],y[k],s[k],C[:,k]; Q,_r=np.linalg.qr((C/s).T); Y=y/s; Y=Y-Q@(Q.T@Y)
    def gain(f,fd):
        p=2*np.pi*(f*x+.5*fd*x*x); A=[]
        for h,o in extra: A+=[np.cos(h*p+2*np.pi*o*x),np.sin(h*p+2*np.pi*o*x)]
        A=(np.array(A)/s).T; A=A-Q@(Q.T@A); q,_=np.linalg.qr(A); return ((q.T@Y)**2).sum()
    F=f0+np.arange(-3,3.01,.12)/sp; G=np.array([[gain(f,g) for g in fdg] for f in F]); i,j=np.unravel_index(G.argmax(),G.shape); z0=np.argmin(abs(fdg))
    st=fdg[1]-fdg[0]; F2=F[i]+np.linspace(-.15,.15,21)/sp; D2=fdg[j]+np.linspace(-1.2,1.2,25)*st; H=np.array([[gain(f,g) for g in D2] for f in F2]); a,c=np.unravel_index(H.argmax(),H.shape); rs=1+(len(y)-H.max())/len(y)*0
    pr=H.max(0); jj=(Y@Y-H.max())/(len(y)-len(C)-8); ok=pr>H.max()-jj; er=max(np.ptp(D2[ok])/2,st*.05); u=86400.**2
    print('%s N=%d span %.0f d | gain %.0f, with no period change %.0f | nudot %.3e +- %.1e Hz/s | published %s | P %.5f s'%(nm,len(y),sp,H.max()/jj,G[:,z0].max()/jj,D2[c]/u,er/u,known,86400/F2[a]))
u=86400.**2
w=sys.argv[1]
if w=='a':
    d=load(['arsco_g.csv','arsco_r.csv'],245.447,-22.88619); Po=.14853528; f=86400/118.20 
    # published beat period 0.00136804583 d (Stiller+ 2018 / Pelisoli+ 2022)
    fb=1/0.0013680458481; run('AR Sco (beat)',d,fb,Po,[(1,0),(2,0),(1,1/Po),(2,1/Po)],np.arange(-1.2e-16,1.21e-16,4e-18)*u,'-4.74e-17')
else:
    d=load(['j1539_g.csv','j1539_r.csv'],234.884,50.46076,.3); P=414.7915404/86400
    # eclipsing binary: treat the orbit as the clock, 2 harmonics; f at 2018.3; nudot = -Pdot/P^2, Pdot=-2.373e-11
    run('ZTF J1539+5027',d,1/P,None,[(1,0),(2,0),(3,0)],np.arange(-3e-16,3.01e-16,6e-18)*u,'+1.379e-16')
