import sys; sys.path.insert(0,'/home/user/astro-hunter/swarm_wow_2026_12')
from tools import *
m=pd.read_pickle('../seismic/master.pkl'); g=m[(m.DNu.between(11,20))&m.lDP.notna()&(m.EvolSt=='RGB')&m.GaiaDR3.notna()].copy()
g['sid']=g.GaiaDR3.astype(str).str.strip(); g=g[g.sid.str.isdigit()]; g['sid']=g.sid.astype('int64')
L=[]
ids=list(g.sid)
for i in range(0,len(ids),250):
    L.append(gaia("select source_id,parallax,parallax_error,phot_g_mean_mag,bp_rp,ruwe from gaiadr4.gaia_source where source_id in (%s)"%','.join(map(str,ids[i:i+250])),budget_s=60))
d=pd.concat(L); g=g.merge(d.rename(columns={'source_id':'sid'}),on='sid',suffixes=('','_4')); g.to_pickle('gm.pkl'); print(len(ids),len(g))
