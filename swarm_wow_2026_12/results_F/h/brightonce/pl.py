import pandas as pd,numpy as np,sys,glob,matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
ids=[int(x) for x in sys.argv[2:]]; d=pd.concat([pd.read_parquet(f) for f in glob.glob('[abe][12]_0*.parquet')]); d=d[d.source_id.isin(ids)]
n=len(ids); nc=4; nr=-(-n//nc); f,a=plt.subplots(nr,nc,figsize=(20,2.7*nr),squeeze=False)
for x,i in zip(a.flat,ids):
    g=d[d.source_id==i].drop_duplicates('transit_id').sort_values('g_obs_time'); t=g.g_obs_time+55197
    for b,c in(('bp_mag','b'),('rp_mag','r'),('g_mag','k')): x.plot(t,g[b]-g[b].median(),'.',c=c,ms=4)
    x.set_title(f'{i} G={g.g_mag.median():.2f}',fontsize=9); r=np.nanpercentile(g.g_mag-g.g_mag.median(),[0,100]); x.set_ylim(r[1]*1.4+.01,r[0]*1.4-.01)
plt.tight_layout(); plt.savefig(sys.argv[1],dpi=65)
