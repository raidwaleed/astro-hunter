import pandas as pd,numpy as np,glob
s=pd.read_csv('sel.csv').set_index('source_id');e=pd.concat([pd.read_parquet(f) for f in glob.glob('bx_*.parquet')]).drop_duplicates(['source_id','transit_id']);e['t']=e.g_obs_time+55197.0
def runs(t,g,bp,rp,sgn):
    x=sgn*g;sg=max(1.48*np.median(abs(x-np.median(x))),1.5);sm=pd.Series(x).rolling(3,center=True,min_periods=2).median().values
    k=int(np.argmax(sm));A=sm[k]
    if A<max(30,6*sg): return None
    a=b=k
    while a>0 and sm[a-1]>.25*A:a-=1
    while b<len(x)-1 and sm[b+1]>.25*A:b+=1
    o=np.ones(len(x),bool);o[max(0,a-1):b+3]=0
    if a<4 or b>len(x)-5 or b-a+1<3: return None
    dur=t[b+1]-t[a-1];span=t[b]-t[a]
    if span<8 or dur>600 or o.sum()<12: return None
    if np.sort(x[o])[-2]>.35*A or (x[o]>.6*A).any(): return None
    hi=np.arange(a,b+1);r=lambda y:sgn*(np.nanmedian(y[hi][np.argsort(-x[hi])[:max(3,len(hi)//2)]])-np.nanmedian(y[o]))
    kk=a+int(np.argmax(x[a:b+1]));return A,span,dur,r(bp),r(rp),t[kk]-t[a-1],t[b+1]-t[kk],t[kk]
R=[]
for i,g in e.groupby('source_id'):
    if i not in s.index: continue
    g=g.dropna(subset=['g_mag']).sort_values('t');f=lambda c:((g[c]-g[c].median())*1e3).values
    for ev,sgn in(('up',-1),('dip',1)):
        q=runs(g.t.values,f('g_mag'),f('bp_mag'),f('rp_mag'),sgn)
        if q: R.append((i,ev,*q))
R=pd.DataFrame(R,columns='source_id ev A span dur abp arp rise fall tpk'.split()).merge(s[['ra','dec','m','bp_rp','MG','ag','teff','ev']].rename(columns={'ev':'pre'}),left_on='source_id',right_index=True);R['chrom']=R.abp/R.arp;R.to_csv('runs.csv',index=False)
S=s[s.index.isin(e.source_id.unique())];cut=lambda d:(pd.cut(d.MG,[1.4,2.4,3.3,4.2,4.6]),pd.cut(d.bp_rp,[.2,.42,.8,1.1]))
print('stars with epochs',len(S));print(pd.concat([S.groupby(list(cut(S)),observed=True).size().rename('n')]+[R[R.ev==v].groupby(list(cut(R[R.ev==v])),observed=True).size().rename(v) for v in('up','dip')]+[R[(R.ev==v)&(R.chrom>1.15)].groupby(list(cut(R[(R.ev==v)&(R.chrom>1.15)])),observed=True).size().rename(v+'_blue') for v in('up','dip')],axis=1).fillna(0).astype(int).to_string())
F=R[R.MG.between(2.4,3.3)&R.bp_rp.between(.42,.8)]
for v in('up','dip'):
    q=F[F.ev==v];print(v,'n',len(q),'med A %.0f chrom %.2f rise<fall %d/%d median dur %.0f MG(dered) %.2f teff %.0f'%(q.A.median(),q.chrom.median(),(q.rise<q.fall).sum(),len(q),q.dur.median(),(q.MG-q.ag).median(),q.teff.median()))
print(F[(F.ev=='up')&(F.chrom>1.15)].sort_values('A',ascending=False).head(12).round(2).to_string())
