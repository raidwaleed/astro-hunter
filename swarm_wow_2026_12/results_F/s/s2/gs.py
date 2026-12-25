import sys;sys.path.insert(0,'/home/user/astro-hunter/swarm_wow_2026_12')
from tools import *
T=1734533812483812736
c=pd.read_csv('/home/user/astro-hunter/swarm_wow_2026_12/gaia_dr4_schema/columns.csv.gz')
ap=[x for x in c.iloc[:,0].unique() if 'astrophysical' in x];print(ap)
for i in (T,6033785806546839936,5698817012142459136):
    try: d=dr4_lists(i);print(i,d[d.n>0].to_string(),flush=True)
    except Exception as e: print('lists fail',repr(e)[:150],flush=True)
for t,i in [('gaiadr3.astrophysical_parameters',T),('gaiadr4.astrophysical_parameters',T)]:
    try:
        d=gaia(f'select * from {t} where source_id={i}').T.dropna();print(t);print(d.to_string()[:3500],flush=True)
    except Exception as e: print(t,'fail',repr(e)[:150],flush=True)
