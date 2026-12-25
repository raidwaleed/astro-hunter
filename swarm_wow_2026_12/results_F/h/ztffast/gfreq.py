import sys; sys.path.insert(0,'/home/user/astro-hunter/swarm_wow_2026_12')
from tools import *
import glob
a=pd.read_csv('targets.csv').source_id.tolist()
h=[l.split('\t')[0].strip() for l in open('hsd.tsv') if l[:1] not in '#\n-']; h=[int(x) for x in h if x.isdigit()]
ids=list(dict.fromkeys(a+h)); L=[]
for i in range(0,len(ids),700):
    c=','.join(map(str,ids[i:i+700]))
    try:
        d=gaia(f"select source_id,frequency,amplitude_estimate,mean_of_fov_abbe_values,number_of_fov_transits from gaiadr4.vari_short_timescale where source_id in ({c})",big=True,budget_s=150)
        L.append(d); print(i,len(d),flush=True); pd.concat(L).to_csv('gaia_st.csv',index=False)
    except Exception as e: print(i,'FAIL',str(e)[:700][-300:],flush=True)
print('DONE')
