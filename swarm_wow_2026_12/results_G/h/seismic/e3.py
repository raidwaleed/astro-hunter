import os,sys; os.environ['WOW_WORK']='/tmp/claude-0/s/552795760201/scratchpad/wow'; sys.path.insert(0,'/home/user/astro-hunter/swarm_wow_2026_12')
from tools import *
def t(n,f):
    try: x=f(); print('##',n); print(x.dropna(axis=1,how='all').T.to_string()[:3500] if hasattr(x,'to_string') else str(x)[:3000],flush=True)
    except Exception as e: print('##',n,'FAILED',str(e)[:200],flush=True)
i='2052545186930924800'
t('neigh 8845313',lambda:gaia("select source_id,phot_g_mean_mag,distance(point(300.2384,45.02451),point(ra,dec))*3600 as sep from gaiadr4.gaia_source where 1=contains(point(ra,dec),circle(300.2384,45.02451,0.006))"))
t('neigh 2442382',lambda:gaia("select source_id,phot_g_mean_mag,distance(point(291.22949,37.77549),point(ra,dec))*3600 as sep from gaiadr4.gaia_source where 1=contains(point(ra,dec),circle(291.22949,37.77549,0.006))"))
t('src',lambda:gaia(f"select * from gaiadr4.gaia_source where source_id={i}")[['ruwe','astrometric_excess_noise','ipd_frac_multi_peak','ipd_gof_harmonic_amplitude','rv_single_outlier_probability','fraction_double_lined','rv_nb_transits','rv_renormalised_gof','rvs_spec_sig_to_noise','phot_variable_flag']])
t('rvstat',lambda:gaia(f"select * from gaiadr4.vari_rad_vel_statistics where source_id in ({i},2082162108874588672)"))
t('nonlin',lambda:gaia(f"select * from gaiadr4.nss_non_linear_spectro where source_id={i}"))
t('mult',lambda:gaia(f"select * from gaiadr4.nss_multiplicity where source_id in ({i},2082162108874588672)"))
t('masses',lambda:gaia(f"select * from gaiadr4.nss_masses where source_id in (2082162108874588672,2135043159268779648)"))
t('claims',lambda:claims(291.22949,37.77549,i,('KIC 2442382',)))
t('claims2',lambda:claims(300.2384,45.02451,'2082162108874588672',('KIC 8845313',)))
