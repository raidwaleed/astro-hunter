from t import *
d=pd.read_csv('zp.csv'); d=d[d.spid==7]; ids=','.join(str(int(x)) for x in d.gaia_source_id if x>0)
g=gaia(f"select source_id,radial_velocity,radial_velocity_error,phot_g_mean_mag from gaiadr3.gaia_source where source_id in ({ids})")
m=d.merge(g,left_on='gaia_source_id',right_on='source_id'); m=m[(m.radial_velocity_error<3)&(m.rv>-900)]; x=m.rv-m.radial_velocity
print(len(m),'median LRS-Gaia',x.median(),'MAD sd',1.48*(x-x.median()).abs().median(), np.sort(x.values).round(1))
