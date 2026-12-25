from w import *
d=pd.read_parquet('cmp.parquet');sel=pd.read_parquet('sel.parquet'); num=int(sys.argv[1]); fl=.3
T,K,al,sun,sep=build(num,d,sel); rng=np.random.default_rng(11); m=M(T,K,al,sun,fl); fs=np.arange(1/120,2.5,.33/1850); g=prepgrid(m,fs,70)
y=T.y.values;w=T.win.values;W=np.unique(w);mu=np.array([np.average(y[w==k]) for k in W]);ix=np.searchsorted(W,w);wi=y-mu[ix]
Y=[y*m.w]+[(mu[rng.permutation(len(W))][ix]*rng.choice([-1,1],len(W))[ix]+wi*rng.choice([-1,1],len(W))[ix])*m.w for _ in range(1500)]
Y=np.array(Y).T;Y=Y-m.Q@(m.Q.T@Y);c0=(Y**2).sum(0);c,a=scanc(m,fs,g,Y);r=c.min(0)/c0
print(num,'real',r[0],'null n<=real',(r[1:]<=r[0]).sum(),'of 1500; lowest',np.sort(r[1:])[:6].round(3),'abs chi2 null <= real',(c.min(0)[1:]<=c[:,0].min()).sum())
