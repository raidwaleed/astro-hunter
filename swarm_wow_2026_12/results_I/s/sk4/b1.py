from per import *
import time
n=int(sys.argv[1]); o=prep(load(n)); T=o.t.max()-o.t.min(); print(n,len(o),'span',T,'rms',o.res.std(),dict(o.sb.value_counts()))
f=np.arange(1,62,.18/T); t0=time.time(); P=scan(o,f); N=len(o); print('nf',len(f),time.time()-t0)
print('BLIND 1-62 c/d',peaks(f,P,N,14)); b=f[P.argmax()]; print('best f',b,'2-max P h',48/b,'1-max',24/b)
rng=np.random.default_rng(1); 
g=lambda k:np.random.permutation(k)
nul=[]
for k in range(6):
    q=o.copy(); q['res']=q.groupby('sb').res.transform(lambda x:rng.permutation(x.values)); nul.append(round(lp(scan(q,f[::1]),N).min(),1)); 
    if time.time()-t0>45: break
print('null best lp',nul); o.to_pickle(f'o{n}.pkl')
