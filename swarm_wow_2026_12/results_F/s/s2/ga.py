import sys;sys.path.insert(0,'/home/user/astro-hunter/swarm_wow_2026_12')
from tools import *
import zipfile
b=pd.read_csv('blue.csv');b=b[b.g.between(13.7,14.7)&b.bp_rp.between(-0.5,-0.22)]
b['p']=abs(b.g-14.25)+2*abs(b.bp_rp+.34);b=b.sort_values('p').head(300)
ids=[1734533812483812736,6033785806546839936,5698817012142459136]+[int(i) for i in b.source_id if i!=1734533812483812736]
# map dr3->dr4
m=gaia("select dr3_source_id,source_id from gaiadr4.dr3_neighbourhood where dr3_source_id in (%s)"%','.join(map(str,ids)));m.to_csv('map.csv',index=False);print(len(m),flush=True)
ids=list(dict.fromkeys(ids[:3]+[int(x) for x in m.source_id]))
for k in range(0,min(len(ids),300),50):
    try:
        r=epoch(ids[k:k+50]);open(f'ep_{k}.bin','wb').write(r);print(k,len(r),r[:4],flush=True)
    except Exception as e: print(k,'FAIL',repr(e)[:200],flush=True)
