import sys; sys.path.insert(0,'/home/user/astro-hunter/swarm_wow_2026_12'); from tools import *
import pandas as pd,numpy as np,io
I={'P2447040':1563969464181577856,'P2455498a':1419322146836299392,'P2455498b':1419322146837882112}
try:
    r=gaia("select source_id,phot_g_mean_mag from gaiadr4.gaia_source where 1=contains(point('ICRS',ra,dec),circle('ICRS',159.9288,-0.7079,0.0008))",budget_s=40); print(r); I['P31715']=int(r.source_id[0])
except Exception as e: print('31715 cone',str(e)[:100])
for n,s in I.items():
    try:
        d=pd.read_csv(io.BytesIO(epoch([s],'EPOCH_PHOTOMETRY'))); d.to_csv(f'gaia_{n}.csv'); 
        for b in('g','bp','rp'):
            t=d[b+'_obs_time']; t=t+55197 if t.median()<20000 else t-2400000.5; f=d[b+'_flux']; m=f.notna(); q=pd.DataFrame({'t':t[m],'f':f[m]/f[m].median()}); q['h']=((q.t-56800)//182).astype(int); print(n,b,[(56800+91+182*k,len(g),round(g.f.median(),3),round(1.25*g.f.std()/max(len(g),1)**.5,3)) for k,g in q.groupby('h')])
    except Exception as x: print(n,'FAIL',str(x)[:200])
    sys.stdout.flush()
