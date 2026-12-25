import sys;sys.path.insert(0,'/home/user/astro-hunter/swarm_wow_2026_12')
from tools import *
d=pd.read_csv('hosts_tic.csv',dtype={'GAIA':str});d=d[(d.vtan>100)&d.GAIA.notna()&(d.plx>0)]
print(len(d))
out=[]
for i in range(0,len(d),150):
    ids=','.join(d.GAIA.iloc[i:i+150])
    out.append(gaia(f"select s.source_id,s.ra,s.dec,s.parallax,s.parallax_error,s.pmra,s.pmdec,s.ruwe,s.phot_g_mean_mag as g,s.bp_rp,s.radial_velocity as rv,s.radial_velocity_error as erv,a.mh_gspspec,a.fem_gspspec,a.flags_gspspec,a.teff_gspspec,a.logg_gspspec,a.mh_gspphot,a.teff_gspphot,a.radius_gspphot,a.radius_flame,a.mass_flame from gaiadr3.gaia_source as s left join gaiadr3.astrophysical_parameters as a on a.source_id=s.source_id where s.source_id in ({ids})"))
g=pd.concat(out);g['source_id']=g.source_id.astype(str)
m=d.merge(g,left_on='GAIA',right_on='source_id',suffixes=('_t',''))
from astropy.coordinates import SkyCoord;import astropy.units as u
m=m[m.parallax>0]
m['vt']=4.74047*np.hypot(m.pmra,m.pmdec)/m.parallax
c=SkyCoord(ra=m.ra.values*u.deg,dec=m.dec.values*u.deg,distance=1000/m.parallax.values*u.pc,pm_ra_cosdec=m.pmra.values*u.mas/u.yr,pm_dec=m.pmdec.values*u.mas/u.yr,radial_velocity=m.rv.fillna(0).values*u.km/u.s)
v=c.galactic.velocity.d_xyz.to(u.km/u.s).value
m['U'],m['V'],m['W']=v[0]+11.1,v[1]+12.24,v[2]+7.25
m['vtot']=np.where(m.rv.notna(),np.sqrt(m.U**2+m.V**2+m.W**2),np.nan)
a=pd.read_csv(WORK+'/lists/exofop_toi_cache.csv',low_memory=False)[['TIC ID','TOI','TFOPWG Disposition','Period (days)','Depth (ppm)','Duration (hours)','Planet Radius (R_Earth)','Comments']]
a.columns=['ID','name','disp','P','dep','dur','Rp','com']
b=pd.read_csv(WORK+'/lists/exofop_ctoi_cache.csv',low_memory=False)[['TIC ID','CTOI','User Disposition','Period (days)','Depth ppm','Duration (hrs)','Planet Radius (R_Earth)','Notes','Promoted to TOI']]
b=b[b['Promoted to TOI'].isna()].drop(columns='Promoted to TOI');b.columns=a.columns
t=pd.concat([a,b]);t['com']=t.com.astype(str).str[:60]
m['ID']=m.ID.astype(int)
r=t.merge(m,on='ID').sort_values('vt',ascending=False)
r.to_csv('halo_toi.csv',index=False)
s=r[(r.parallax>8*r.parallax_error)&((r.vt>130)|(r.vtot>150))]
pd.set_option('display.width',300,'display.max_columns',50,'display.max_rows',300)
print(len(s),s.ID.nunique());print(s[['ID','name','disp','P','dep','dur','Rp','Tmag','rad','parallax','ruwe','vt','rv','vtot','mh_gspspec','mh_gspphot','MH','com']].round(2).to_string(index=False))
