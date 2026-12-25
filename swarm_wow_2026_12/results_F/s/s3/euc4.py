import sys; sys.path.insert(0,'/home/user/astro-hunter/swarm_wow_2026_12'); from tools import *
import pandas as pd
def t(n,s,q):
    try: r=tap(s,q,budget_s=45); print('##',n,len(r)); print(r.T.dropna().to_string()[:6000] if len(r)==1 else r.to_string()[:3000],flush=True); return r
    except Exception as e: print('##',n,'FAIL',str(e)[:300],flush=True)
r=t('L1 all','euclid',"select * from dr1.mer_catalogue_deep_survey where object_id=-609537570499176492")
if r is not None: r.to_csv('L1_euclid.csv')
r=t('L2 deep','euclid',"select object_id,right_ascension,declination,flux_vis_psf,fluxerr_vis_psf,flux_h_templfit,flux_y_templfit,point_like_prob from dr1.mer_catalogue_deep_survey where right_ascension between 60.2720 and 60.2731 and declination between -48.1694 and -48.1684")
for T,i in(('dr1.phz_photo_z_deep_survey',-609537570499176492),('dr1.phz_classification_deep_survey',-609537570499176492),('dr1.phz_photo_z_wide',-602725809481688363)):
    t(T,'euclid',f"select * from {T} where object_id={i}")
