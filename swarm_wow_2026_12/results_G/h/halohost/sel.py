import glob,numpy as np,pandas as pd,tic
from astropy.coordinates import SkyCoord,Galactocentric
import astropy.units as u
g=pd.concat([pd.read_csv(f) for f in sorted(glob.glob('g_??.csv'))]).drop_duplicates('source_id').reset_index(drop=True)
g['MG']=g.g+5*np.log10(g.parallax)-10
g['vtan']=4.74047*np.hypot(g.pmra,g.pmdec)/g.parallax
x=g.bp_rp;g['tmag']=g.g-0.00522555*x**3+0.0891337*x**2-0.633923*x+0.0324473
# colour Teff (metal-poor dwarfs, rough) and radius
T=g.teff.where(g.teff.between(3500,7500),8900-3700*x+560*x*x*0.9)
g['T']=T
bc=np.interp(T,[3500,4000,4500,5000,5500,6000,6500,7000],[-0.95,-0.55,-0.31,-0.16,-0.06,0.0,0.03,0.04])
L=10**(-0.4*(g.MG+bc-4.74));g['rad']=np.sqrt(L)*(5772/T)**2
g['mass']=np.interp(g.MG,[2.8,4.5,5.5,6.5,7.5,8.5,9.5],[0.85,0.8,0.72,0.62,0.52,0.42,0.33])
c=SkyCoord(ra=g.ra.values*u.deg,dec=g.dec.values*u.deg,distance=1000/g.parallax.values*u.pc,pm_ra_cosdec=g.pmra.values*u.mas/u.yr,pm_dec=g.pmdec.values*u.mas/u.yr,radial_velocity=g.rv.fillna(0).values*u.km/u.s)
v=c.galactic.velocity.d_xyz.to(u.km/u.s).value
U,V,W=v[0]+11.1,v[1]+12.24,v[2]+7.25
g['U'],g['V'],g['W']=U,V,W;g['vtot']=np.where(g.rv.notna(),np.sqrt(U*U+V*V+W*W),np.nan)
print(len(g),'halo vtot>180:',(g.vtot>180).sum(),'mh<-1',(g.mh<-1).sum())
t=tic.run(g);print(t.columns.tolist()[:80],len(t));t.to_pickle('tic_raw.pkl')
g.to_pickle('g.pkl')
