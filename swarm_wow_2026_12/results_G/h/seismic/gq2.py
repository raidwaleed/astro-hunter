import os,sys; os.environ['WOW_WORK']='/tmp/claude-0/s/552795760201/scratchpad/wow'; sys.path.insert(0,'/home/user/astro-hunter/swarm_wow_2026_12')
from tools import *
import pandas as pd
pd.set_option('display.width',250)
a=pd.read_pickle('master.pkl')
I=[9508757,8824776,4350501,11615984,3849996,9508595,6048066,2442382,8742874,8845313,8694617,10920746,8879491,4169517,10724193,6437547,3854943]
m=a[a.KIC.isin(I)].set_index('GaiaDR3')
ids=','.join(m.index)
n=gaia(f"select dr3_source_id,source_id as dr4_source_id,magnitude_difference,angular_distance,probable_match from gaiadr4.dr3_neighbourhood where dr3_source_id in ({ids})")
print(n)
d4=','.join(n.dr4_source_id.astype(str))
g=gaia(f"select source_id,ra,dec,parallax,parallax_error,pmra,pmdec,phot_g_mean_mag,bp_rp,ruwe,radial_velocity,radial_velocity_error,rv_nb_transits,rv_renormalised_gof,rv_single_outlier_probability,fraction_double_lined,vbroad,vbroad_error,phot_variable_flag,phot_variable_best_class,ipd_frac_multi_peak from gaiadr4.gaia_source where source_id in ({d4})")
g=g.merge(n,left_on='source_id',right_on='dr4_source_id'); g['KIC']=g.dr3_source_id.astype(str).map(m.KIC)
g.to_csv('gaia_cands.csv',index=False); 
for tb in ('nss_two_body_orbit','nss_two_body_orbit_supp','nss_acceleration_astro','nss_acceleration_astro_supp','nss_non_linear_spectro','rv_combined_orbital_solutions','vari_rotation_modulation','vari_summary','rvs_two_body_orbit'):
    try:
        x=gaia(f"select * from gaiadr4.{tb} where source_id in ({d4})"); print('##',tb,len(x)); 
        if len(x): x.to_csv(f'g_{tb}.csv',index=False); print(x.iloc[:,:14].to_string())
    except Exception as e: print('##',tb,'FAILED',str(e)[:150])
print(g.drop(columns=['dr4_source_id','dr3_source_id']).T.to_string())
