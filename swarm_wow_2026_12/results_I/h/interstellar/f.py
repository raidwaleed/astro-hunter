import sys; sys.path.insert(0,'/tmp/claude-0/s/703135925861/scratchpad/wow/h/interstellar/fwd')
from lib import *
import pandas as pd, warnings; warnings.filterwarnings('ignore')
d=pd.read_parquet('../../shared/sbdb.parquet',columns=['full_name','spkid','class','epoch','e','q','i','om','w','tp','A1','A2','A3','sigma_e','data_arc','n_obs_used','last_obs','first_obs','two_body'])
d=d[(d.e>0.7)&(d.q*(1+d.e)/(1-d.e).where(d.e<1,1e-9)>5)&(d['class'].isin(['HYP','COM','PAR','HTC','JFc','JFC','CTc','ETc','CEN','TNO','HYA','OMB','AST'])|(d.e>.9))&(d.last_obs.astype(str)>'2020')&d.sigma_e.notna()&(d.epoch>2456000)]
print(len(d),flush=True); rows=[]
for r in d.itertuples():
    ng=[0 if x!=x else x for x in (r.A1,r.A2,r.A3)]+[G0,4.6142,2.15,5.093,2.808,0]
    try: y,t,m=go([r.e,r.q,r.tp,r.om,r.w,r.i],r.epoch,ng,dir=1,rmax=80.,mind=True)
    except Exception as x: continue
    if t>2499000: continue
    rows.append((r.full_name,r.spkid,r._3 if hasattr(r,'_3') else '',r.e,r.q,(1-r.e)/r.q*1e6,invA(y)*1e6,m[4],m[5],r.last_obs,r.n_obs_used,np.linalg.norm(y[:3])))
o=pd.DataFrame(rows,columns='name spk cls e q helio fut dJ dS last n rf'.split()).sort_values('fut'); o.to_csv('fwd.csv',index=False)
print(len(o)); print(o[o.fut<-300].head(45).to_string())
