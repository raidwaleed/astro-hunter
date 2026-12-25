# identical follow-up chain (CV gain, fold agreement, circular chi2) on every scrambled passer and on real passers
import sys; sys.argv=['x','0']; import cv as C; from conf import *; from cv import cv
import cv as CVM
n0=pd.read_csv('null.csv'); d=pd.read_parquet('all.parquet').drop_duplicates('num')
n0['fa']=(n0.num-1)//700*700+1; n0['gap']=n0.lp2-n0.lp; ps=n0[(n0.lp<-6)&(n0.gap>1.8)]
r=d.set_index('num').loc[n0.num]; r=r[(r.lp<-6)&(r.lp2-r.lp>1.8)]
def ev(o,tag,n):
    CVM.windows0=windows(o['t0']); f,c,c0=scan(o,w=CVM.windows0); P=1/f[np.argmin(c)]; g=[cv(o,seed=s) for s in range(4)]
    a0,a6,a4,x,er=circ(o,P); ag=np.mean([np.abs(1/np.array(q[1])-1/P)<0.0015 for q in g])
    print(tag,n,'N',len(o['t']),'nw',CVM.windows0.max()+1,'P %.4f'%P,'CV',np.round([q[0] for q in g],1),'mean %.1f same-P %.2f'%(np.mean([q[0] for q in g]),ag),'chi2 %.0f/%.0f/%.0f'%(a0,a6,a4),'circ F %.2f'%(((a4-a6)/2)/(a6/(len(o['t'])-7))),'amp %.2f km'%abs(x[0]),flush=True)
for n in r.index: o,_=load(n); o['t0']=o['t']; ev(o,'REAL',n)
for fa,g in n0.groupby('fa',sort=False):
    if not set(g.num)&set(ps.num): continue
    rng=np.random.default_rng(fa); D=pd.read_parquet(f'dl/tr_{fa:06d}.parquet'); G=dict(list(D[D.source_id.isin(-4284967296+10*g.num)].groupby('source_id')))
    for n in g.num:
        o=prep(G[-4284967296+10*n],n); w=windows(o['t']); off=rng.uniform(-60,60,w[-1]+1)[w]
        if n in set(ps.num): o['t0']=o['t']; o['t']=o['t']+off; ev(o,'NULL',n)
