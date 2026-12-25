import requests,re
from astroquery.mast import Observations as O
t=O.query_criteria(target_name='38125059',obs_collection=['TESS'])
print(t['obs_id','sequence_number','t_exptime','provenance_name','dataproduct_type'].to_pandas().to_string())
