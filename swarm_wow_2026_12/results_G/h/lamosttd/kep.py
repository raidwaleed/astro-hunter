import os
for k in('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS'):os.environ[k]='1'
import pickle,sys,numpy as np,pandas as pd
from scipy.optimize import least_squares
from multiprocessing import Pool
V=pickle.load(open('mrs_v.pkl','rb'))
def E(M,e):
    M=np.mod(M+np.pi,2*np.pi)-np.pi;x=M+e*np.sin(M)
    for _ in range(30):x=x-(x-e*np.sin(x)-M)/(1-e*np.cos(x))
    return x
def basis(t,P,e,T0):
    x=E(2*np.pi*(t-T0)/P,e);d=1-e*np.cos(x);c=(np.cos(x)-e)/d;s=np.sqrt(1-e*e)*np.sin(x)/d
    return np.c_[np.ones(len(t)),c,s]   # gam+K e cos w, K cos w, -K sin w
def lin(t,v,w,P,e,T0):
    A=basis(t,P,e,T0);c=np.linalg.lstsq(A*w[:,None],v*w,rcond=None)[0];return c,v-A@c
def night(u):
    t,v,d=V[u];k=np.round(t-0.17).astype(int);n=np.unique(k)
    T=np.array([t[k==x].mean() for x in n]);M=np.array([np.median(v[k==x]) for x in n]);S=np.array([np.hypot(1.0,(max(v[k==x].std(),1.5))/np.sqrt((k==x).sum())) for x in n])
    return T,M,S
def fitP(T,M,S,P):
    w=1/S;best=None;B=np.ptp(T)
    for e in(0.02,.25,.5,.7):
        for f in np.arange(0,1,.125 if e>.4 else .25):
            def fun(x):
                P_,e_=x[0],x[1]
                return lin(T,M,w,P_,e_,T.mean()+x[2]*P)[1]*w
            try:r=least_squares(fun,[P,e,f],bounds=([P*(1-.1*P/B)-1e-6,0,-1],[P*(1+.1*P/B)+1e-6,.85,2]),x_scale=[P*P/B*.02,.1,.1],loss='soft_l1',max_nfev=60)
            except Exception: continue
            if best is None or r.cost<best[0]:best=(r.cost,r.x)
    c0,x=best;c,rs=lin(T,M,w,x[0],x[1],T.mean()+x[2]*P);K=np.hypot(c[1],c[2])
    return c0,x[0],x[1],K,rs
def multi(u,extra=()):
    from per import gls
    T,M,S=night(u);f=np.arange(1/(1.5*np.ptp(T)),2.2,.15/np.ptp(T));p=gls(T,M,f)
    o=[];
    for i in np.argsort(-p):
        if all(abs(f[i]-f[j])>1/np.ptp(T) for j in o):o.append(i)
        if len(o)>=14:break
    R=[]
    for P in list(1/f[o])+list(extra):
        c,P_,e,K,rs=fitP(T,M,S,P);R.append((c,P_,e,K,1.4826*np.median(abs(rs)),abs(rs).max(),1.0361e-7*K**3*P_*(1-e*e)**1.5))
    R=sorted(R);return u,len(T),R
def R1(a): return multi(a[0],(a[1],))
if __name__=='__main__':
    g=pd.read_csv('good.csv').head(int(sys.argv[1]));PP=dict(zip(g.uid,g.P1))
    with Pool(2) as p:
        for u,n,R in p.imap(R1,[(u,PP[u]) for u in g.uid]):
            print(u,n,'nights',flush=True)
            for r in R[:4]:print('   cost %.1f P %.4f e %.2f K %.1f mad %.1f max %.1f f %.3f'%r,flush=True)
