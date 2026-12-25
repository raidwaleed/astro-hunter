import pandas as pd,numpy as np
pd.set_option('display.width',260); pd.set_option('display.max_columns',40)
d=pd.concat([pd.read_csv('s0.csv'),pd.read_csv('s1.csv')]); d.to_csv('survey.csv',index=False)
import runpy; runpy.run_path('cmp.py'); d=pd.read_csv('merged.csv'); d['s']=d[['sig','sigr']].max(axis=1); d['snr']=-d.orig/d.s
g=d[d.sig.notna()&(d.orig>-1e5)]; print('total',len(d),'with cov',d.sig.notna().sum(),'nominal open',(d.orig<0).sum(), 'open>97.5% clones',(g.fopen>=.975).sum(), 'A/ or TNO objects',d.name.str.contains(r'A/|\(\d{4} [A-Z]{2}').sum())
good=g[g.s<50]
rng=np.random.default_rng(5)
for lab,m in [('q<1.5',good.q<1.5),('1.5-3',(good.q>=1.5)&(good.q<3)),('q>=3',good.q>=3)]:
    x=good[m]; nn=[]
    for _ in range(2000):
        tr=np.where(x.orig>60,x.orig,rng.uniform(0,60,len(x))); o=tr+rng.standard_normal(len(x))*x.s; nn.append([(o<0).sum(),(-o/x.s>2).sum(),(-o/x.s>3).sum()])
    print(lab,'N',len(x),'real open/>2s/>3s',(x.orig<0).sum(),(x.snr>2).sum(),(x.snr>3).sum(),' null mean',np.mean(nn,0).round(2))
c=['name','q','orig','s','snr','fopen','ng','arc','n','last','enc','code']
print(d[(d.q>1.5)&(d.orig<0)&(d.snr>1)&(d.orig>-1e6)][c].sort_values('q').to_string())
print('A/ and asteroidal'); print(d[d.name.str.contains(r'A/|\(\d{4} [A-Z]{2}')&(d.orig<300)][c].sort_values('orig').to_string())
print('2025-26, orig<40'); print(d[(d['last'].astype(str)>'2025')&(d.orig<40)&(d.orig>-1e6)&(d.s<400)][c].sort_values('orig').to_string())
