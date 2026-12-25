import pandas as pd,numpy as np,glob
L=[]
for y in range(2018,2027):
    d=pd.read_parquet(f'gmn_{y}.parquet'); d['yr']=y; L.append(d)
d=pd.concat(L,ignore_index=True); n0=len(d)
d=d.drop_duplicates('id'); n1=len(d)
ra,de=np.radians(d.ra.astype(float)),np.radians(d.dec.astype(float)); e=np.radians(23.4392911)
x=np.cos(de)*np.cos(ra);yy=np.cos(de)*np.sin(ra);z=np.sin(de)
y2=yy*np.cos(e)+z*np.sin(e); z2=-yy*np.sin(e)+z*np.cos(e)
d['lam']=np.degrees(np.arctan2(y2,x))%360; d['bet']=np.degrees(np.arcsin(z2.clip(-1,1))); d['scl']=(d.lam-d.sol)%360
d['er']=np.hypot(d.era*np.cos(de),d.edec)
ok=(d.er<1.0)&(d.evg/d.vg<0.05)&(d.qc>=5)&(d.vg>8)&(d.vg<75)&d.sol.notna()&(d.er>0)&(d.evg>0)
print(n0,n1,ok.sum(),'unlab',(ok&(d.iau<0)).sum()); 
d=d[ok].reset_index(drop=True); print(d.groupby('yr').size()); print(d[d.iau>0].iau.nunique(),'labels')
for c in('lam','bet','scl','er'):d[c]=d[c].astype('float32')
d.to_parquet('clean.parquet')
