import numpy as np, pandas as pd, zipfile, io, re
# 1. Gaia epoch photometry at transit phase
P=3.969451;T0=2459181.110088
z=zipfile.ZipFile('ep.zip')
for n in z.namelist():
    d=pd.read_csv(io.BytesIO(z.read(n)));i=n.split('_')[-1][:-4]
    def col(c): 
        v=d[c]
        return v if v.dtype.kind=='f' else v.astype(str).str.strip('()[]"').str.split(',').apply(lambda q:np.nanmedian([float(x) if x.strip() not in('','nan','NaN','null','None') else np.nan for x in q]))
    t,m,fo=col('g_obs_time'),col('g_mag'),col('g_flux_over_error'); jd=t.values+(2455197.5 if t.median()<4000 else 0)
    if i=='1693818007850160896': np.savez('ep_E.npz',t=jd,m=m.values); print(i,'raw t',t.iloc[0]); continue
    ph=(jd-T0+P/2)%P-P/2; k=abs(ph)<.045
    r=m-np.nanmedian(m); print(i,len(d),'scatter %.4f'%(1.4826*np.nanmedian(abs(r))),'in/near transit (h,dmag):',[(round(a*24,2),round(b,4)) for a,b in zip(ph[k],r[k])],'faintest',np.round(np.sort(r)[::-1][:4],3))
# 2. kinematics
from astropy.coordinates import SkyCoord,Galactocentric,CartesianDifferential,LSR
import astropy.units as u
c=SkyCoord(ra=80.04420809*u.deg,dec=-50.61488164*u.deg,distance=1000/2.7815*u.pc,pm_ra_cosdec=50.592*u.mas/u.yr,pm_dec=-114.76*u.mas/u.yr,radial_velocity=216.2*u.km/u.s)
g=c.galactic; v=g.velocity.d_xyz.to(u.km/u.s).value; vl=v+np.array([11.1,12.24,7.25]); print('UVW hel',v,'heliocentric |v| %.0f, LSR |v| %.0f'%(np.linalg.norm(v),np.linalg.norm(vl)),'Vtan',4.74*125.42/2.7815)
gc=c.transform_to(Galactocentric(galcen_distance=8.178*u.kpc,galcen_v_sun=CartesianDifferential([11.1,248,7.25]*u.km/u.s))); x=gc.cartesian.xyz.to(u.kpc).value;vv=gc.velocity.d_xyz.to(u.km/u.s).value; print('Lz',(x[0]*vv[1]-x[1]*vv[0]),'v_gal',np.linalg.norm(vv))
# 3. bound
import itertools
A=dict(ra=80.04420808849399,de=-50.61488164043288,plx=2.7418,pr=50.5922,pd=-114.7595,rv=216.2,m=.85)
for nm,B in {'B':dict(ra=80.04385123503131,de=-50.61481124397604,plx=2.6238,pr=50.8979,pd=-114.7478,ep=.19,er=.21,epl=.139,m=.58),'C':dict(ra=80.03980153620519,de=-50.61704751325488,plx=2.78155,pr=50.8083,pd=-114.9074,ep=.0133,er=.0135,epl=.0214,rv=224.05,erv=6.2,m=.57)}.items():
    s=np.hypot((B['ra']-A['ra'])*np.cos(np.radians(A['de'])),B['de']-A['de'])*3600; au=s*1000/2.7815
    dpm=np.hypot(B['pr']-A['pr'],B['pd']-A['pd']); dv=4.74*dpm/2.7815; ve=np.sqrt(2*887*(A['m']+B['m']+(0.58 if nm=='C' else 0))/au); print(nm,'sep %.2f" = %.0f au, dv_sky %.2f km/s (dpm %.3f+-%.3f), v_esc %.2f'%(s,au,dv,dpm,np.hypot(B['ep'],B['er']),ve),'dplx sig %.1f'%((B['plx']-A['plx'])/np.hypot(B['epl'],.022)))
nb=pd.read_csv('nb_D.csv'); print('stars <90":',len(nb),'chance',len(nb)*(12.8/90)**2)
