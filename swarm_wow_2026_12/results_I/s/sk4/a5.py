from w import *
d=pd.read_parquet('cmp.parquet');sel=pd.read_parquet('sel.parquet'); num=int(sys.argv[1]); P0=float(sys.argv[2])
T,K,al,sun,sep=build(num,d,sel); m=M(T,K,al,sun,.3); fs=np.arange(2.5,14,.3/1850); g=prepgrid(m,fs,50); c,a=scanc(m,fs,g,m.y[:,None]); c=c[:,0]; q=c.copy(); o=[]
for _ in range(5): i=q.argmin(); o.append((round(fs[i],4),round(q[i],1))); q[abs(fs-fs[i])<.01]=9e9
print(num,'2.5-14 c/d best',o); print('6-param ellipse at P0',m.gen(P0)[0])
# leave-one-window-out with P,pole refit locally
F=lambda x:np.array([np.cos(x[2])*np.cos(x[1]),np.cos(x[2])*np.sin(x[1]),np.sin(x[2])])
fs=np.array([1/P0]);g=prepgrid(m,fs,400);c,a=scanc(m,fs,g,m.y[:,None]);pp=g[0][a[0,0]]; x0=[P0,np.arctan2(pp[1],pp[0]),np.arcsin(pp[2])]
w=T.win.values; A=B=0;n=0; signs=0;nw=0
for k in np.unique(w):
    tr=w!=k; mt=M(T[tr].reset_index(drop=True),K[tr],al[tr],sun[tr],.3)
    def co(x):
        X=mt.circX(x[0],F(x)); b,*_=np.linalg.lstsq(X,mt.y,rcond=None); return mt.y-X@b
    s=least_squares(co,x0,x_scale=[1e-3,.1,.1]); b,*_=np.linalg.lstsq(mt.circX(s.x[0],F(s.x)),mt.y,rcond=None)
    ph=2*np.pi*T.tl.values/s.x[0]; aa,bb=mt.basis(F(s.x)); u=al@aa/T.kpm.values;v=al@bb/T.kpm.values; mod=np.c_[u*np.cos(ph)+v*np.sin(ph),-u*np.sin(ph)+v*np.cos(ph)]@b
    # orbit terms from training
    Kw=K*m.w[:,None]; co1,*_=np.linalg.lstsq(Kw[tr],((T.y.values-mod)*m.w)[tr],rcond=None); r1=((T.y.values-mod)*m.w-Kw@co1)[~tr]
    co0,*_=np.linalg.lstsq(Kw[tr],(T.y.values*m.w)[tr],rcond=None); r0=(T.y.values*m.w-Kw@co0)[~tr]
    A+=r0@r0;B+=r1@r1; signs+=r1@r1<r0@r0; nw+=1
print('LOWO predictive chi2 no moon %.0f moon %.0f; windows improved %d/%d'%(A,B,signs,nw))
