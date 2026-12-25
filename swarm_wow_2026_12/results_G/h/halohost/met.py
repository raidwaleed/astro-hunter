import sys;sys.path.insert(0,'/home/user/astro-hunter/swarm_wow_2026_12')
from tools import *
pd.set_option('display.width',250,'display.max_columns',80)
ids='1937219405154435456,4772544432132063616,1693818007850161024,5124256868755887232,793401341425993984,1563904489916251008,6213556473055423744,4682593939915662720'
n=gaia(f"select dr3_source_id,source_id as dr4_source_id from gaiadr4.dr3_neighbourhood where dr3_source_id in ({ids})",budget_s=60)
i4=','.join(n.dr4_source_id.astype(str))
for t,c in (('ap_rvs','teff_gspspec,logg_gspspec,mh_gspspec,mh_gspspec_lower,mh_gspspec_upper,mh_gspspec_calib,mh_gspspec_ann'),('ap_xp','teff_gspphot,mh_gspphot,mh_gspphot_lower,mh_gspphot_upper,radius_gspphot,radius_flame'),('ap_chem','fem_gspspec,fem_gspspec_lower,fem_gspspec_upper,alfe_gspspec'),('gaia_source','teff,logg,mh,ruwe,radial_velocity,radial_velocity_error,rv_renormalised_gof,rv_nb_transits,rv_chisq_pvalue,ipd_frac_multi_peak')):
    for k in range(2):
        try: print(gaia(f"select source_id,{c} from gaiadr4.{t} where source_id in ({i4})",budget_s=60).to_string());break
        except Exception as e:
            print(t,repr(e)[-300:])
            c=','.join(x for x in c.split(',') if x not in('rv_chisq_pvalue','rv_nb_transits','rv_renormalised_gof'))
