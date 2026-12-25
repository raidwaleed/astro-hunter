import pandas as pd,numpy as np
from an import load,feats
pd.set_option('display.width',320,'display.max_columns',60,'display.max_rows',300)
s=load(['AST']);S0=s.copy()
s['nb']=(s.midpointMjdTai*4).round()
s=s[s.reliability>.5].sort_values('reliability',ascending=False)
gg=s.groupby(['diaObjectId','band','nb']);nn_=gg.cumcount();cnt=gg.psfFlux.transform('size');mf=gg.psfFlux.transform('mean');s['psfFlux']=mf;s['psfFluxErr']=s.psfFluxErr/cnt**.5;s=s[nn_==0]
q=s.groupby('diaObjectId').agg(neg=('psfFlux','min'),n=('ra','size'),k=('midpointMjdTai',lambda x:x.round().nunique()),sc=('dec','std'),tf=('templateFlux','median'),g=('xm_gaiadr3_DR3Name','last'))
print('all',len(q),'multi-night',(q.k>=2).sum(),'with neg',((q.k>=2)&(q.neg<0)).sum())
keep=q[(q.neg>0)&(q.k>=2)&(q.n>=3)&(q.sc*3600<.4)&q.g.isin(['nan','Fail'])].index;print('keep',len(keep));s=s[s.diaObjectId.isin(keep)]
f=feats(s,.5)
m=s.assign(ts=s.templateFlux/s.templateFluxErr).groupby('diaObjectId').agg(tm=('templateFlux','median'),ts=('ts','median'),ext=('extendedness','median'))
f=f.set_index('oid').join(m);f.to_pickle('feat_AST.pkl')
ng=s[s.reliability>.5].groupby('diaObjectId').midpointMjdTai.apply(lambda x:x.round(0).nunique());f['nn']=ng
print('objects',len(f),'TNS',f.tns.notna().sum(),f.ty.value_counts().to_dict())
c=f[(f.neg==0)&f.gaia.isin(['nan','Fail'])&(f.scat<.25)&(f.nn>=2)]
print('clean',len(c),'TNS',c.tns.notna().sum(),'faint-template(<150nJy)',(c.tm<150).sum(), 'of which TNS',(c[c.tm<150].tns.notna()).sum())
c=c.copy();c['tmag']=31.4-2.5*np.log10(c.tm.clip(lower=1))
c.to_pickle('ast_clean.pkl')
k=['n','nn','ra','dec','t0','dur','pk','bands','tns','ty','z','tmag','ug','ur','gr','ri','rz','iz','zy','fade','rise','sim','scat','ext']
print(c[c.tns.isna()][k].round(2).sort_values('pk').head(90).to_string())
