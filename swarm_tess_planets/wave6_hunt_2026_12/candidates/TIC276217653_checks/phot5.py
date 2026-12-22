"""Known red-dwarf scale check: absolute magnitude, colour, mass, radius; space motion."""
import numpy as np,pandas as pd
from astropy.coordinates import SkyCoord,Galactocentric,CartesianDifferential,LSR
import astropy.units as u
plx,G=6.6817,14.7343;print('distance pc %.1f'%(1000/plx),'M_G %.2f'%(G+5*np.log10(plx/100)))
c=SkyCoord(ra=224.4347*u.deg,dec=-40.7054*u.deg,distance=1000/plx*u.pc,pm_ra_cosdec=-43.77*u.mas/u.yr,pm_dec=-61.90*u.mas/u.yr,radial_velocity=89.78*u.km/u.s)
v=c.transform_to(LSR()).galactic.velocity.d_xyz.to(u.km/u.s);print('UVW LSR',v.round(1),'total %.0f km/s'%np.linalg.norm(v.value))
d=pd.read_pickle('t_all2.pkl');r=d[d.tic==276217653].iloc[0];print('adopted mass %.3f radius %.3f'%(r.mass,r.rad))
a=((r.mass*(3.233186/365.25)**2)**(1/3));T=3560*np.sqrt(r.rad*0.00465047/(2*a));print('a %.4f au  Teq (zero albedo) %.0f K  insolation %.1f'%(a,T,(r.rad**2*(3560/5772)**4)/a**2))
