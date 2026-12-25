import pandas as pd,numpy as np
from hec import hec
v=pd.read_csv('varwise_hecate.csv').merge(hec(),on='PGC')
v=v.rename(columns={'W1_amp':'w1_amp','W2_amp':'w2_amp','W1mag_x':'w1mag','W2mag_x':'w2mag','Plx':'plx','e_Plx':'e_plx'})
for c in ('variability_snr','w1_amp','w2_amp','w1mag','w2mag','n_obs','plx','e_plx'): v[c]=pd.to_numeric(v[c],errors='coerce')
v['c12']=v.w1mag-v.w2mag; print(len(v)); print(np.histogram(v.sep,[0,2,5,10,20,30]))
print(v.vartype.value_counts().to_dict()); print(v.blended_source.value_counts().head().to_dict(),v.latent_artifact.value_counts().head().to_dict())
print(v[['variability_snr','w1_amp','w2_amp','c12','n_obs']].describe())
n=v[v.sep<4]; print('nuclear',len(n),'quiet',(n.c12<.5).sum(),'quiet no W1mag',n.c12.isna().sum()); print(n[n.c12<.5].vartype.value_counts().to_dict())
o=v[(v.sep>=4)&(v.sep<20)&~(v.plx/v.e_plx>4)];print('offnuc',len(o)); 
K=pd.concat([pd.read_csv('papers/wang26.csv').iloc[:,:3].set_axis(['n','ra','dec'],axis=1)])
from numpy import cos,radians,hypot
def near(ra,de,T,r=5): 
    s=hypot((T.ra-ra)*cos(radians(de)),T.dec-de)*3600; i=s.idxmin(); return T.n[i] if s[i]<r else ''
v['wang']=[near(a,d,K) for a,d in zip(v.ra,v.dec)]; print('Wang26 in varwise-hecate',(v.wang!='').sum())
v.to_csv('v.csv',index=False)
