import pandas as pd,numpy as np
from scipy.spatial import cKDTree
i=pd.read_csv('idx.csv')
have=set(i.tic)
oba=pd.read_csv('J_A+A_652_A120_0.csv'); eb=pd.read_csv('J_A+A_652_A120_1.csv'); te=pd.read_csv('J_ApJS_258_16_0.csv')
print('2min tics',len(have),'oba',len(oba),'oba&2min',oba.TIC.isin(have).sum())
v=pd.read_csv('vsx.tsv',sep='\t',comment='#',skiprows=0,dtype=str).iloc[2:]
v.columns=[c.strip() for c in v.columns]
for c in ['RAJ2000','DEJ2000','max','Period']: v[c]=pd.to_numeric(v[c],errors='coerce')
v['Type']=v.Type.str.strip()
v=v[v.Type.str.contains(r'E|ELL')&~v.Type.str.contains('DSCT\|GDOR')|v.Type.str.contains('EA|EB|EW|ELL')]
v=v.dropna(subset=['RAJ2000','DEJ2000','Period'])
xyz=lambda r,d:np.c_[np.cos(np.radians(d))*np.cos(np.radians(r)),np.cos(np.radians(d))*np.sin(np.radians(r)),np.sin(np.radians(d))]
o2=oba[oba.TIC.isin(have)].reset_index(drop=True)
d,k=cKDTree(xyz(o2.RAJ2000,o2.DEJ2000)).query(xyz(v.RAJ2000,v.DEJ2000))
m=d<np.radians(4/3600)
P={}
def add(t,p,src,tm,name='',typ=''):
    if t in have and p==p and .35<p<8 and tm<12.5 and t not in P: P[t]=dict(tic=t,P=p,src=src,Tmag=tm,name=name,typ=typ)
nm={}
for a,b in zip(v[m].itertuples(),k[m]): nm[int(o2.TIC[b])]=(a.Name.strip(),a.Type,a.Period)
tmag=dict(zip(oba.TIC,oba.Tmag))
for r in te[['TIC','Per','Tmag','Morph']].itertuples(): add(int(r.TIC),r.Per,'TEBC',r.Tmag,*(nm.get(int(r.TIC),('',''))[:2]))
for r in eb[['TIC','eclPer','Tmag']].itertuples(): add(int(r.TIC),r.eclPer,'IJ',r.Tmag,*(nm.get(int(r.TIC),('',''))[:2]))
for t,(n,ty,p) in nm.items(): add(t,p,'VSX',tmag[t],n,ty)
p=pd.DataFrame(P.values()); p['oba']=p.tic.isin(oba.TIC)
p['nsec']=p.tic.map(i.groupby('tic').sector.nunique())
print(len(p),p.groupby(['src','oba']).size(),p.nsec.describe())
for t in (355151781,160268882,63328020,184743498,435850195): print(t,p[p.tic==t].values.tolist(),t in have,t in set(oba.TIC))
p.to_csv('pool.csv',index=False)
