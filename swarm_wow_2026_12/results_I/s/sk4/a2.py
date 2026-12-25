from w import *
import time
d=pd.read_parquet('cmp.parquet');sel=pd.read_parquet('sel.parquet'); num=int(sys.argv[1]);fl=float(sys.argv[2]) if len(sys.argv)>2 else .3
T,K,al,sun,sep=build(num,d,sel); rng=np.random.default_rng(3)
m=M(T,K,al,sun,fl); fs=np.arange(1/120,2.5,.25/1850); g=prepgrid(m,fs,100)
y=T.y.values; w=T.win.values; W=np.unique(w); mu=np.array([np.average(y[w==k]) for k in W]); ix=np.searchsorted(W,w); wi=y-mu[ix]
Y=[y*m.w]
for _ in range(200): Y.append((mu[rng.permutation(len(W))][ix]*rng.choice([-1,1],len(W))[ix]+wi*rng.choice([-1,1],len(W))[ix])*m.w)
for _ in range(100): # permute whole transits
    p=rng.permutation(len(y)); Y.append(y[p]*m.w)
Y=np.array(Y).T; Y=Y-m.Q@(m.Q.T@Y); c0=(Y**2).sum(0); t0=time.time(); c,a=scanc(m,fs,g,Y); b=c.min(0); r=b/c0
print(num,'real chi2',c0[0],b[0],'ratio',r[0],'P',1/fs[c[:,0].argmin()],'| null window-scramble ratio min/median',r[1:201].min(),np.median(r[1:201]),'transit-perm',r[201:].min(),np.median(r[201:]),'%.0fs'%(time.time()-t0))
# split halves CV
def cv(tr):
    te=~tr; o=[]
    Tt=T[tr].reset_index(drop=True); mt=M(Tt,K[tr],al[tr],sun[tr],fl); gt=prepgrid(mt,fs,100); ct,at=scanc(mt,fs,gt,mt.y[:,None]); i=ct[:,0].argmin(); f=fs[i]
    # refine
    pp=gt[0][at[i,0]]; F=lambda x:np.array([np.cos(x[2])*np.cos(x[1]),np.cos(x[2])*np.sin(x[1]),np.sin(x[2])])
    def co(x):
        X=mt.circX(x[0],F(x)); k,*_=np.linalg.lstsq(X,mt.y,rcond=None); return mt.y-X@k
    s=least_squares(co,[1/f,np.arctan2(pp[1],pp[0]),np.arcsin(pp[2])],x_scale=[1e-3,.1,.1]); P=s.x[0]; k,*_=np.linalg.lstsq(mt.circX(P,F(s.x)),mt.y,rcond=None)
    # predict test: fixed moon params, test-half orbit terms free
    a_,b_=mt.basis(F(s.x)); ph=2*np.pi*T.tl.values/P; c_,q=np.cos(ph),np.sin(ph); u=al@a_/T.kpm.values; v=al@b_/T.kpm.values
    mod=np.c_[u*c_+v*q,-u*q+v*c_]@k
    me=M(T[te].reset_index(drop=True),K[te],al[te],sun[te],fl); r0=me.c0; z=me.p((y-mod)[te]*me.w); return P,mt.c0,2*s.cost,r0,z@z,te.sum()
srt=np.sort(ct0:=c[:,0])
for lab,tr in [('odd win',w%2==0),('even win',w%2==1),('first half',T.t.values<T.t.median()),('second',T.t.values>=T.t.median())]+[('rand',np.isin(w,rng.permutation(W)[:len(W)//2])) for _ in range(6)]:
    print(lab,'P %.4f train %.0f->%.0f | test %.0f->%.0f n=%d'%cv(tr))
