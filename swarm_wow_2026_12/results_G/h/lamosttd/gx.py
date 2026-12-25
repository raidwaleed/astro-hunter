import os,sys;os.environ['WOW_WORK']='/tmp/claude-0/s/552795760201/scratchpad/wow'
sys.path.insert(0,'/home/user/astro-hunter/swarm_wow_2026_12')
from tools import *;import numpy as np,pandas as pd
from concurrent.futures import ThreadPoolExecutor
def chunked(tmpl,ids,n=800,w=3):
    ids=[int(i) for i in ids if int(i)>0];ch=[ids[i:i+n] for i in range(0,len(ids),n)]
    def f(c):
        return gaia(tmpl.format(','.join(map(str,c))),big=True)
    with ThreadPoolExecutor(w) as ex:return pd.concat(list(ex.map(f,ch)),ignore_index=True)
def full(ids3,out):
    m=chunked("select dr3_source_id,source_id as dr4_source_id,angular_distance,magnitude_difference from gaiadr4.dr3_neighbourhood where dr3_source_id in ({})",ids3)
    m=m.sort_values('angular_distance').drop_duplicates('dr3_source_id');print('map',len(m),flush=True)
    ids=m.dr4_source_id.unique()
    g=chunked("select source_id,ra,dec,parallax,parallax_error,pmra,pmdec,phot_g_mean_mag,bp_rp,ruwe,radial_velocity,radial_velocity_error,rv_nb_transits,rv_renormalised_gof,rv_assumed_sb2,vbroad,teff,logg,phot_variable_best_class from gaiadr4.gaia_source where source_id in ({})",ids)
    print('src',len(g),flush=True)
    a=chunked("select source_id,solution_type,period,eccentricity,semi_amplitude_primary,mass_function,flags,significance from gaiadr4.nss_two_body_orbit where source_id in ({})",ids);print('nss',len(a),flush=True)
    b=chunked("select source_id,period as lia_p,semi_amplitude_primary as lia_k,eccentricity as lia_e from gaiadr4.rvs_two_body_orbit where source_id in ({})",ids);print('lia',len(b),flush=True)
    m.to_csv(out+'_map.csv',index=False);g.to_csv(out+'_src.csv',index=False);a.to_csv(out+'_nss.csv',index=False);b.to_csv(out+'_lia.csv',index=False)
if __name__=='__main__':
    D=pd.read_csv('mrs_sum.csv.gz');q=D[(D.nn>=7)&(D.dv>45)];full(q.gp.unique(),'gx')
