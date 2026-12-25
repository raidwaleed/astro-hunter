import pandas as pd,numpy as np,sys
from search import prep
from known import near
def early(w1,w2,e1,e2):
    n=len(w1)
    if n<14: return None
    b=slice(n//2,n); q1,q2=np.median(w1[b]),np.median(w2[b]); s1,s2=max(np.std(w1[b]),.012),max(np.std(w2[b]),.015)
    a,c=q1-w1,q2-w2; k=0
    while k<n and a[k]>2.5*s1 and c[k]>2.5*s2: k+=1
    if k<2: return None
    p=int(np.argmax(c[:k])); A1,A2=a[:k].max(),c[:k].max()
    ok=A1>.08 and A2>.12 and A2>.9*A1 and s1<.25*A1 and s2<.25*A2 and p<=2 and k<=n//2
    return dict(k=k,p=p,A1=A1,A2=A2,s1=s1,s2=s2,q1=q1,c12=q1-q2,ok=bool(ok))
rng=np.random.default_rng(1); D=pd.concat([pd.read_csv(f) for f in ('lc_s3s.csv','lc_tapb.csv')]).drop_duplicates(['id','mjd']); R=[];N=dict(shuf=0,inv=0,rev=0);n=0
for k,d in D.groupby('id'):
    d=prep(d); w=[d[c].values for c in ('w1','w2','w1e','w2e')]
    if len(d)<14: continue
    n+=1; r=early(*w); o=rng.permutation(len(d))
    for m,x in (('shuf',[y[o] for y in w]),('inv',[-w[0],-w[1],w[2],w[3]]),('rev',[y[::-1] for y in w])):
        z=early(*x); N[m]+=bool(z and z['ok'])
    if r and r['ok']: r.update(id=k,ra=d.ra.median(),dec=d.dec.median(),known=near(d.ra.median(),d.dec.median())); R.append(r)
x=pd.DataFrame(R); print('early tier objects',n,'pass',len(x),'null',N); print(x.sort_values('A2',ascending=False).round(3).to_string() if len(x) else '')
x.to_csv('res_early.csv',index=False)
