import sys; sys.path.insert(0,'/home/user/astro-hunter/swarm_wow_2026_12'); from tools import *
import numpy as np
r=tap('irsa',"select column_name from tap_schema.columns where table_name='euclid_dr1_mer_catalogue_wide_survey'"); c=list(r.iloc[:,0]); print(len(c),[x for x in c if any(k in x for k in('aper','point','ra','dec','flux_vis','fwhm','flag','det','ext'))][:90])
for t in('euclid_dr1_mer_catalogue_wide_survey','euclid_dr1_mer_catalogue_deep_survey','euclid_q1_mer_catalogue','euclid_dr1_mer_catalogue_deep_mode','euclid_dr1_mer_catalogue_wide_mode'):
  for k,(a,d) in {'L1':(60.95370,-49.91767),'L2':(60.27255,-48.16890)}.items():
    try:
        q=tap('irsa',f"select * from {t} where contains(point('ICRS',ra,dec),circle('ICRS',{a},{d},0.0035))=1",budget_s=60)
        q.to_csv(f'euc_{t}_{k}.csv'); print(t,k,len(q)); 
        co=[x for x in ('object_id','ra','dec','flux_vis_psf','fluxerr_vis_psf','flux_h_templfit','flux_j_templfit','flux_y_templfit','flux_g_ext_decam_templfit','flux_r_ext_decam_templfit','point_like_prob','det_quality_flag','vis_det') if x in q]
        q['sep']=np.hypot((q.ra-a)*np.cos(np.radians(d)),q.dec-d)*3600; print(q.sort_values('sep')[['sep']+co].head(6).to_string())
    except Exception as e: print(t,k,'FAIL',str(e)[:300])
