# leave-windows-out: period search and fit repeated without the held-out windows, then predict them. gain>0 = real predictive power
import sys; from look import *
def sub(o,m): return {k:np.ascontiguousarray(v[m]) for k,v in o.items()}
def cv(o,t=None,K=8,seed=0,f0=None):
    o=dict(o); 
    if t is not None: o['t']=t
    w=windows0; W=w.max()+1; fold=np.random.default_rng(seed).permutation(W)%K; g=0;h=0;Ps=[]
    tm=o['t'].mean()
    for k in range(K):
        m=fold[w]!=k; q=sub(o,m); ww=np.unique(w[m],return_inverse=True)[1]
        f,c,c0=scan(q,w=ww); P=1/f[np.argmin(c)]; Ps.append(P)
        def X(z): 
            a=2*np.pi*(z['t']-tm)/P; return np.c_[z['u']*np.cos(a)[:,None],z['u']*np.sin(a)[:,None],z['s']]
        Wt=X(q)/q['sig'][:,None]; reg=np.diag(np.r_[np.ones(6)/ (5.0**2),1/100.]); p=np.linalg.solve(Wt.T@Wt+reg,Wt.T@(q['y']/q['sig']))
        s_=q['s']/q['sig']; k1=(s_@(q['y']/q['sig']))/(s_@s_+.01)
        z=sub(o,~m); r1=(z['y']-X(z)@p)/z['sig']; r0=(z['y']-k1*z['s'])/z['sig']
        g+=(np.log1p(r0**2/8)*4.5).sum()-(np.log1p(r1**2/8)*4.5).sum()
    return g,Ps
for n in (sys.argv[2:] if __name__=="__main__" else []):
    n=int(n); o,d=load(n) if int(sys.argv[1])==0 else (prep((lambda D:D[D.source_id==-4284967296+10*n])(pd.read_parquet(H+'/dl/controls.parquet')),n),None)
    windows0=windows(o['t']); f,c,c0=scan(o); P=1/f[np.argmin(c)]; g=[cv(o,seed=s) for s in range(4)]
    nul=[]; rng=np.random.default_rng(5)
    for k in range(12):
        t=o['t']+rng.uniform(-60,60,windows0.max()+1)[windows0]; nul.append(cv(o,t=t,seed=k)[0])
    ag=np.mean([np.abs(1/np.array(x[1])-1/P)<0.0015 for x in g])
    print(n,'P %.4f'%P,'CV gain',np.round([x[0] for x in g],1),'folds finding same P %.2f'%ag,'null gain median %.1f max %.1f'%(np.median(nul),max(nul)),flush=True)
