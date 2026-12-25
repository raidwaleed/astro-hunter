import sys;sys.path.insert(0,'/home/user/astro-hunter/swarm_wow_2026_12')
from tools import *
ids='5390050335756327040,2049132405932583680,6160666115465003904'
d=gaia(f"select * from gaiadr4.nss_two_body_orbit where source_id in ({ids})")
skip=('corr_vec','solution_id')
for i,r in d.iterrows():
    print('---',{k:(float(f'{v:.6g}') if isinstance(v,float) and k not in('period','t_periastron') else v) for k,v in r.dropna().items() if k not in skip and len(str(v))<60})
s=pd.read_csv('src.csv',index_col=0)
for c in s.columns:
    r=s[c].dropna()
    ks=[k for k in r.index if any(k.startswith(x) for x in ('source_id','ra','dec','parallax','pm','radial','rv_','ruwe','phot_g_mean_mag','bp_rp','teff','logg','mh','ipd','vbroad','non_s','vari','has','distance','rad','lum','astrometric_params','astrometric_exc')) and 'corr' not in k and 'rad' !=k]
    print('==',{k:r[k] for k in ks if not k.startswith('has')})
    print([k for k in ks if k.startswith('has') and str(r[k]).lower() in('t','true')])
