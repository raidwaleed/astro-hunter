import pandas as pd,numpy as np,time,os
from up import *
v=pd.read_csv('v.csv',keep_default_na=False,low_memory=False)
for c in ('c12','sep','variability_snr','w1_amp','w2_amp','plx','e_plx','blended_source','latent_artifact'): v[c]=pd.to_numeric(v[c],errors='coerce')
v['id']=['V%04d'%i for i in range(len(v))]
ok=(v.blended_source<.5)&(v.latent_artifact<.5)
nuc=ok&(v.sep<4)&(v.c12<.6); off=ok&(v.sep>=4)&(v.sep<20)&~(v.plx/v.e_plx>4)
s=v[(nuc|off)&~v.vartype.isin(['rr','ew','ea','cep'])|(v.wang!='')|((nuc|off)&(v.variability_snr>8))].sort_values('variability_snr',ascending=False)
v.to_csv('v_id.csv',index=False)
C=[('C_adbjsh',342.953459,-20.608018),('C_Arp299B',172.14094,58.56140),('C_acbuuv',154.672586,-13.001884),('C_aamoxe',317.242691,-56.475355)]
L=C+list(zip(s.id,s.ra,s.dec)); print(len(L),flush=True)
B=12
from concurrent.futures import ThreadPoolExecutor
import threading; lk=threading.Lock()
done=set(pd.read_csv('lc_tap.csv',usecols=['id']).id) if os.path.exists('lc_tap.csv') else set()
L=[x for x in L if x[0] not in done]; print(len(L),flush=True)
def job(k):
    b=L[k:k+B]; t=time.time()
    for a in range(3):
        try: d=neowise(range(len(b)),[x[1] for x in b],[x[2] for x in b],timeout=170); break
        except Exception as e: print('fail',k,str(e)[-90:],flush=True); d=None
    if d is not None:
        d['id']=[b[int(i)][0] for i in d.id]
        with lk: d.to_csv('lc_tap.csv',mode='a',header=not os.path.exists('lc_tap.csv'),index=False)
        print(k,len(d),round(time.time()-t),flush=True)
with ThreadPoolExecutor(3) as ex: list(ex.map(job,range(0,len(L),B)))
