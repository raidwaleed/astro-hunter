import sys,numpy as np,pandas as pd
from run2 import fp
from per import ztf
from scipy.optimize import least_squares
from astropy.time import Time
from astropy.coordinates import SkyCoord,EarthLocation
import astropy.units as u
ID={'J2022':('2058001302926573568',305.7170,37.7390,1440/8.8579918),'J0353':('3302538209462061696',58.3156,9.9426,1440/29.13324),'J1620':('4463278341254993920',245.0392,12.9465,1440/24.405878)}
def gaia(n):
    d=pd.read_csv(f'gaia_{ID[n][0]}.csv'); out={}
    for b in ('g','bp','rp'):
        t=d[b+'_obs_time'].values+55197.0-20./86400; F=d[b+'_flux'].values; e=d[b+'_flux_error'].values
        k=np.isfinite(t*F*e); t,F,e=t[k],F[k],e[k]; m=np.median(F); s=1.4826*np.median(abs(F-m)); k=abs(F-m)<6*s
        out[b]=(t[k],F[k]/m-np.mean(F[k]/m),e[k]/m)
    return out
def ls(t,y,w,f,nh=1):
    A=[np.ones_like(t)]
    for h in range(1,nh+1): A+=[np.cos(2*np.pi*h*f*t),np.sin(2*np.pi*h*f*t)]
    A=np.array(A).T*np.sqrt(w)[:,None]; b=y*np.sqrt(w); c,*_=np.linalg.lstsq(A,b,rcond=None); r=b-A@c; C=np.linalg.inv(A.T@A)
    return c,(r**2).sum(),C
if __name__=='__main__':
  for n in sys.argv[1:]:
    _,ra,dec,f0=ID[n]; print('=======',n,'f0',f0)
    G=gaia(n); t,y,e=G['g']; w=np.full(len(t),1/np.var(y)); print('Gaia G n',len(t),'scatter',np.std(y),'med err',np.median(e))
    f,P=fp(t,y,w,8); T=np.ptp(t); o=np.argsort(P)[::-1][:30000]; got=[]
    for i in o:
        if all(abs(f[i]-x)>3/T for x in got):
            got.append(f[i]); print('  Gaia blind f=%.5f P=%.5f dchi2 %.1f'%(f[i],1440/f[i],P[i]))
            if len(got)>4: break
    rng=np.random.default_rng(3); m=[fp(t,rng.permutation(y),w,3)[1].max() for k in range(150)]; print('  gaia shuffles 150 max %.1f 99%% %.1f median %.1f'%(max(m),np.percentile(m,99),np.median(m)),flush=True)
    k=abs(f-f0)<3/T; print('  Gaia power at ZTF f:',P[k].max(), 'aliases +-1,2,3/d:',[round(P[abs(f-f0-a)<3/T].max(),1) for a in(-3,-2,-1,1,2,3,-1.0027,1.0027)])
    # fine-tune frequency per dataset, with time zero T0
    T0=58500.
    L=ztf(n); loc=EarthLocation.of_site('Palomar') if False else EarthLocation.from_geodetic(-116.8650*u.deg,33.3563*u.deg,1712*u.m)
    sc=SkyCoord(ra*u.deg,dec*u.deg)
    def hel(t): return Time(t,format='mjd',scale='utc',location=loc).light_travel_time(sc,'heliocentric').to_value('day')
    D={}
    for b in ('zg','zr','zi'):
        q=[l for l in L if l[1]==b]
        if q: D[b]=(np.concatenate([l[2] for l in q])+69.184/86400,np.concatenate([l[3] for l in q]),np.concatenate([np.full(len(l[3]),1/np.var(l[3])) for l in q]))
    for b in ('g','bp','rp'): D['G_'+b]=(G[b][0],G[b][1],np.full(len(G[b][1]),1/np.var(G[b][1])))
    def fit(ks,fgrid,shift=lambda b,t:t):
        return np.array([sum(ls(shift(b,D[b][0])-T0,D[b][1],D[b][2],ff)[1] for b in ks) for ff in fgrid])
    for lab,ks in (('ZTF',[b for b in D if b[0]=='z']),('Gaia',['G_g','G_bp','G_rp'])):
        g=f0+np.linspace(-1.2,1.2,241)/2000; c=fit(ks,g); i=c.argmin(); g2=g[i]+np.linspace(-1,1,81)*1e-5; c2=fit(ks,g2); j=c2.argmin()
        p=np.polyfit(g2-g2[j],c2,2); fb=g2[j]-p[1]/2/p[0]; sf=1/np.sqrt(p[0]); print(lab,'best f=%.7f +- %.7f  P=%.7f +- %.7f min chi2 %.1f N %d'%(fb,sf,1440/fb,1440/fb**2*sf,c2.min(),sum(len(D[b][0]) for b in ks)))
        if lab=='ZTF':
            for nm,s in (('asis',0),('add helio again',1),('remove helio',-1)):
                cc=fit(ks,g2,lambda b,t:t+s*hel(t)); print('   ZTF time test',nm,'min chi2 %.1f'%cc.min())
    allk=list(D)
    g=f0+np.linspace(-1.2,1.2,481)/2500; 
    # joint, common phase per band free amp: check phase of each band
    c=fit(allk,g); i=c.argmin(); g2=g[i]+np.linspace(-1,1,61)*5e-6; c2=fit(allk,g2); p=np.polyfit(g2-g2[c2.argmin()],c2,2); fb=g2[c2.argmin()]-p[1]/2/p[0]
    print('JOINT f=%.7f +- %.7f P=%.8f +- %.8f'%(fb,p[0]**-.5,1440/fb,1440/fb**2*p[0]**-.5))
    for b in allk:
        t,y,w=D[b]; cc,ch,C=ls(t-T0,y,w,fb); a=np.hypot(cc[1],cc[2]); ph=np.arctan2(-cc[2],cc[1])/2/np.pi; s=np.sqrt(C[1,1]); 
        c0=(w*(y-np.average(y,weights=w))**2).sum(); print('  %-5s n=%4d amp=%.4f +- %.4f phase=%.3f +- %.3f dchi2 %.1f'%(b,len(t),a,s,ph%1,s/a/2/np.pi,c0-ch), 'dchi2 @f/2 %.1f, f/3.. +2f %.1f +3f/2 %.1f'%(c0-ls(t-T0,y,w,fb/2)[1], ch-ls(t-T0,y,w,fb,2)[1], ch-(lambda X:X)(ls(t-T0,y-np.array([np.ones_like(t),np.cos(2*np.pi*fb*(t-T0)),np.sin(2*np.pi*fb*(t-T0))]).T@cc,w,1.5*fb)[1])))
    # O-C by season
    print('  O-C (cycles) by chunk')
    for b in ('G_g','zg','zr'):
        if b not in D: continue
        t,y,w=D[b]; ed=np.linspace(t.min(),t.max()+1,6 if b!='G_g' else 4)
        for l,h in zip(ed[:-1],ed[1:]):
            k=(t>=l)&(t<h)
            if k.sum()<15: continue
            cc,ch,C=ls(t[k]-T0,y[k],w[k],fb); a=np.hypot(cc[1],cc[2]); s=C[1,1]**.5; print('   %s %.0f-%.0f n=%d amp %.3f+-%.3f ph %.3f+-%.3f'%(b,l,h,k.sum(),a,s,(np.arctan2(-cc[2],cc[1])/2/np.pi)%1,s/a/6.283))
