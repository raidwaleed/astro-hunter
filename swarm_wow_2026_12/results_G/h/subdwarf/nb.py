import sys;sys.path.insert(0,'/home/user/astro-hunter/swarm_wow_2026_12')
from tools import gaia
import pandas as pd
b=pd.read_pickle('sample.pkl').set_index('TICID')
for t in map(int,sys.argv[1:]):
    r,d=b.loc[t,['RA_ICRS','DE_ICRS']]
    try:
        q=gaia(f"select source_id,phot_g_mean_mag as g,bp_rp,parallax,parallax_error as pe,ruwe,phot_variable_flag as vf,distance(point({r},{d}),point(ra,dec))*3600 as sep from gaiadr3.gaia_source where contains(point(ra,dec),circle({r},{d},{45/3600}))=1 and phot_g_mean_mag<18.5")
        print(t,b.G[t],b.Name[t],b.SpClass[t]);print(q.sort_values('sep').head(9).round(2).to_string(index=False,header=False))
    except Exception as e:print(t,'FAIL',str(e)[:100])
