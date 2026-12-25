import sys,time; sys.path.insert(0,'/home/user/astro-hunter/swarm_wow_2026_12'); from tools import *
t=time.time()
q="""select v.source_id,v.num_selected_g_fov as n,v.median_mag_g_fov as gmed,v.trimmed_range_mag_g_fov as tr,v.iqr_mag_g_fov as iqr,v.std_dev_mag_g_fov as sd,v.abbe_mag_g_fov as abbe,v.skewness_mag_g_fov as skew,v.time_duration_g_fov as dur,v.trimmed_range_mag_bp as trbp,v.trimmed_range_mag_rp as trrp,
v.in_vari_long_period_variable as lpv,v.in_vari_agn as agn,v.in_vari_yso as yso,v.in_vari_eclipsing_binary as eb,v.in_vari_microlensing as ml,
g.ra,g.dec,g.l,g.b,g.parallax,g.parallax_error,g.pm,g.pmra,g.pmdec,g.ruwe,g.bp_rp,g.phot_g_mean_mag as g,g.ipd_frac_multi_peak as mp,g.phot_variable_best_class as cls
from gaiadr4.vari_summary v join gaiadr4.gaia_source g on g.source_id=v.source_id
where v.trimmed_range_mag_g_fov>0.8 and v.iqr_mag_g_fov>0.35*v.trimmed_range_mag_g_fov and v.abbe_mag_g_fov<0.03 and v.num_selected_g_fov>=20 and v.in_vari_agn='false' and v.in_vari_long_period_variable='false'"""
d=gaia(q,big=True,budget_s=1100)
d.to_csv('pre.csv',index=False); print(len(d),time.time()-t); print(d.describe().T.to_string()); print(d.cls.value_counts())
