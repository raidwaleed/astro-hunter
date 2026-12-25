import requests,re
from astroquery.mast import Observations as O
from astroquery.mast import Catalogs
c=Catalogs.query_region('52.01533 29.47381',radius=.003,catalog='TIC'); print(c['ID','Tmag','Teff','logg','GAIA'][:4]); tic=c['ID'][0]
o=O.query_criteria(target_name=str(tic),dataproduct_type='timeseries'); print(tic,[(r['provenance_name'],r['sequence_number'],r['dataURL']) for r in o])
