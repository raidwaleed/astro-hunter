import pandas as pd,numpy as np,matplotlib;matplotlib.use('Agg');import matplotlib.pyplot as plt
from scipy.stats import fisher_exact
print('fisher 8/1 vs 16/22',fisher_exact([[8,1],[16,22]],alternative='greater')[1],'two-sided',fisher_exact([[8,1],[16,22]])[1])
d=pd.read_parquet('gg_00.parquet');ids=[int(x) for x in open('g.txt')]
f,a=plt.subplots(3,5,figsize=(20,10))
for i,x in zip(ids,a.flat):
    g=d[(d.source_id==i)].sort_values('g_obs_time');t=g.g_obs_time+55197
    for c,k in(('bp_mag','b'),('g_mag','k'),('rp_mag','r')): x.plot(t,(g[c]-g[c].median())*1e3,'.-',c=k,lw=.4,ms=4)
    x.set_ylim(40,-140);x.set_title(f'{i} G={g.g_mag.median():.2f}',fontsize=9)
f.supxlabel('MJD');f.supylabel('mmag from median (up = brighter)');plt.tight_layout();plt.savefig('group.png',dpi=65)
