import sys; sys.path.insert(0,'/home/user/astro-hunter/swarm_wow_2026_12'); from tools import *
import numpy as np
a,d=60.95370,-49.91767
print(tap('euclid',"select table_name,column_name from tap_schema.columns where table_name='dr1.mer_catalogue_wide_survey' and (column_name like '%vis%' or column_name like 'right%' or column_name like 'dec%' or column_name='ra')",budget_s=50).to_string()[:3000],flush=True)
for t in('q1.mer_catalogue','dr1.mer_catalogue_wide_survey','dr1.mer_catalogue_deep_survey','dr1.mer_catalogue_wide_mode'):
  try:
    q=tap('euclid',f"select object_id,right_ascension,declination,flux_vis_psf,fluxerr_vis_psf,flux_h_templfit,flux_y_templfit,point_like_prob from {t} where right_ascension between {a-.01} and {a+.01} and declination between {d-.006} and {d+.006}",budget_s=60)
    q['sep']=np.hypot((q.right_ascension-a)*np.cos(np.radians(d)),q.declination-d)*3600; print(t,len(q)); print(q.sort_values('sep').head(6).to_string(),flush=True)
  except Exception as e: print(t,'FAIL',str(e)[:300],flush=True)
