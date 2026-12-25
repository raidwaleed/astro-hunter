# population null: same selection (lp<-6.5, gap>2.5) on window-scrambled data of small, unlisted objects; reports gap, and real values for same objects
from wob import *; import time
d=pd.read_parquet('all.parquet'); d=d[(d.num>1000)&(d.N>=50)]; d=d.sample(frac=1,random_state=3); L=pd.read_csv('astrometric_satellite_detections.csv').number_mp.unique()
d=d[~d.num.isin(L)]; T0=time.time(); R=[]; cache={}
d['fa']=(d.num-1)//700*700+1
for fa,g in list(d.groupby('fa')):
    D=pd.read_parquet(f'dl/tr_{fa:06d}.parquet'); G=dict(list(D[D.source_id.isin(-4284967296+10*g.num)].groupby('source_id')))
    rng=np.random.default_rng(fa)
    for n in g.num[:75]:
        o=prep(G[-4284967296+10*n],n); w=windows(o['t']); N=len(o['t'])
        off=rng.uniform(-60,60,w[-1]+1)[w]; f,c,c0=scan(o,t=o['t']+off); b=best(f,c,c0,N); R.append((n,N,*b))
    pd.DataFrame(R,columns='num N P lp R P2 lp2'.split()).to_csv('null.csv',index=False)
    if time.time()-T0>600: break
