import sys;sys.path.insert(0,'/home/user/astro-hunter/swarm_wow_2026_12')
from tools import gaia
import pandas as pd
from concurrent.futures import ThreadPoolExecutor
b=pd.read_pickle('sample.pkl');ids=[x for x in b.GaiaEDR3 if x]
ch=[','.join(ids[i:i+450]) for i in range(0,len(ids),450)]
S='v.source_id'
Q={'eb':f"select {S},v.frequency,v.derived_primary_ecl_depth,v.derived_secondary_ecl_depth,v.global_ranking,v.g_num_obs from gaiadr4.vari_eclipsing_binary v where v.source_id in (%s)",
'nss':f"select {S},v.period,v.solution_type,v.semi_amplitude_primary,v.semi_major_axis,v.parallax,v.eccentricity,v.significance,v.mass_ratio from gaiadr4.nss_two_body_orbit v where v.source_id in (%s)",
'cc':f"select {S},v.period,v.mod_min_mass_ratio from gaiadr4.vari_compact_companion v where v.source_id in (%s)",
'st':f"select {S},v.frequency,v.amplitude_estimate from gaiadr4.vari_short_timescale v where v.source_id in (%s)"}
def f(a):
    k,i=a
    try:return k,gaia(Q[k]%ch[i],big=False)
    except Exception as e:print('FAIL',k,i,str(e)[:200],flush=True);return k,None
R={k:[] for k in Q}
with ThreadPoolExecutor(3) as p:
    for k,d in p.map(f,[(k,i) for k in Q for i in range(len(ch))]):
        if d is not None:R[k].append(d);print(k,len(d),flush=True)
for k in R:
    if R[k]:pd.concat(R[k]).to_csv(f'dr4_{k}.csv',index=False)
print('DONE')
