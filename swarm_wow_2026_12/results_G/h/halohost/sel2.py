import pandas as pd,numpy as np
from tess_stars2px import tess_stars2px_function_entry as f
g=pd.read_pickle('g.pkl');t=pd.read_pickle('tic_raw.pkl')
g['source_id']=g.source_id.astype(str)
t=t.merge(g[['source_id','tmag']],on='source_id')
t['dm']=(t.Tmag-t.tmag).abs()
t=t[t.dm<0.6].sort_values('dstArcSec').drop_duplicates('source_id')
g=g.merge(t[['source_id','MatchID','Tmag','dstArcSec','GAIA']].rename(columns=dict(MatchID='tic')),on='source_id')
g['tic']=g.tic.astype(int)
g=g.drop_duplicates('tic')
halo=(g.vtot>180)|((g.rv.isna())&(g.vtan>200))|((g.mh<-1)&(g.vtan>60)&(g.vtot.fillna(999)>100))
g['halo']=halo
g['rp']=g.rad
b=g[halo&(g.ruwe<1.4)&(g.rad.between(0.3,2.0))].copy()
sig=60*10**(0.2*(b.Tmag-10)*1.0)*np.where(b.Tmag>12,10**(0.1*(b.Tmag-12)),1)+30
b['q']=1/(b.rad**2*sig)
b=b.sort_values('q',ascending=False).head(1600)
r=f(np.arange(len(b)),b.ra.values,b.dec.values)
s=pd.DataFrame(dict(i=r[0],s=r[3]));s=s[(s.s>0)&(s.s<=109)].groupby('i').s.apply(lambda x:sorted(set(x)))
b=b.reset_index(drop=True);b['sec']=s.reindex(range(len(b)));b=b[b.sec.notna()]
b['n']=b.sec.str.len()
# cap sectors: keep last 14 to bound cost
b['sec']=b.sec.apply(lambda x:x if len(x)<=12 else x[-12:])
b['q2']=b.q*np.sqrt(b.sec.str.len())
b=b.sort_values('q2',ascending=False).reset_index(drop=True)
b.to_pickle('targets.pkl');g.to_pickle('g2.pkl')
print(len(g),'halo',halo.sum(),'targets',len(b));print(b[['tic','Tmag','rad','T','mh','vtan','vtot','n']].head(12).to_string());print(b.n.describe())
