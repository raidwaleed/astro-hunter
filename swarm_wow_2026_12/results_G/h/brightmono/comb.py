import pickle,glob,pandas as pd,numpy as np,sys
from look1 import gates
H=1/48.
E=[];B=[];K={}
for f in glob.glob('s2/m2_*.pkl'):
    e,b,k=pickle.load(open(f,'rb'));E+=e;B+=b
    for x in k:K.setdefault(x,[]).extend(k[x])
E=pd.DataFrame(E);B=pd.DataFrame(B)
E.to_csv('m2_events.csv',index=False);B.to_csv('m2_lcs.csv',index=False)
E['cofrac']=0.;G=gates(E);E=E[G.all(axis=1)].copy()
def co(r):
    c=n=0;who=[]
    for (s,ca,cc),l in K.items():
        if s!=r.sector or ca!=r.cam: continue
        for tic,(i0,p,q) in l:
            if tic==r.tic: continue
            i=int(r.t0/H)-i0;a=(p if r.sign>0 else q)[max(0,i-6):i+7]
            if len(a) and np.isfinite(a).any(): n+=1;hit=np.nanmax(a)>4;c+=hit
    return c/max(n,1)
E['cofrac']=[co(r) for r in E.itertuples()];E=E[E.cofrac<.12]
T=set(pd.read_csv('../../lists/exofop_toi_cache.csv',low_memory=False)['TIC ID']);C=set(pd.read_csv('../../lists/exofop_ctoi_cache.csv',low_memory=False)['TIC ID'])
E['known']=['TOI' if t in T else 'CTOI' if t in C else '' for t in E.tic]
d=pd.read_csv('tic_bright2.csv').drop_duplicates('tic').set_index('tic');E['Teff']=E.tic.map(d.Teff);E['rad']=E.tic.map(d.rad);E['Rp']=(E.dep*1e-6)**.5*E.rad*109
E.to_csv('m2_pass.csv',index=False)
print('LCs',len(B),'stars',B.tic.nunique(),B.groupby('sector').size().to_dict())
print('dips pass',(E.sign>0).sum(),'known',((E.sign>0)&(E.known!='')).sum(),'flips',(E.sign<0).sum(),'| D>=6 dips',((E.sign>0)&(E.dur>=6)).sum(),'flips',((E.sign<0)&(E.dur>=6)).sum())
pd.set_option('display.width',250)
k=E[(E.sign>0)&(E.known=='')].sort_values('dur');print(k[['tic','sector','cam','ccd','tmag','Teff','rad','rms6','score','t0','dur','dep','sap','stepL','stepR','Rp','nsim','edge','cofrac']].round(2).to_string())
print(E[E.sign<0].dur.value_counts().to_dict())
