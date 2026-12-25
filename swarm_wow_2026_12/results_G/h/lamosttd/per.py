import pickle,numpy as np,pandas as pd,sys,time
from multiprocessing import Pool
D=pd.read_csv('mrs_sum.csv.gz');V=pickle.load(open('mrs_v.pkl','rb'))
def grid(T): return np.arange(1/(1.5*T),4.2,0.12/T)
def gls(t,v,f,chunk=4000):
    # floating-mean sinusoid chi2 reduction
    out=np.empty(len(f));y=v-v.mean();yy=(y*y).sum()
    for i in range(0,len(f),chunk):
        a=2*np.pi*np.outer(f[i:i+chunk],t);c=np.cos(a);s=np.sin(a)
        n=len(t);C=c.mean(1);S=s.mean(1);cc=(c*c).mean(1)-C*C;ss=1-(c*c).mean(1)-S*S;cs=(c*s).mean(1)-C*S
        yc=(c@y)/n;ys=(s@y)/n;d=cc*ss-cs*cs;d[d<1e-9]=np.inf
        out[i:i+chunk]=(ss*yc**2+cc*ys**2-2*cs*yc*ys)/d*n/yy
    return out
def nights(t,v):
    k=np.round(t-0.17).astype(int);return k
def run(u,rng=None):
    t,v,d=V[u];k=nights(t,v);uk,inv=np.unique(k,return_inverse=True)
    if rng is not None:   # null: permute the night means between nights, keep within-night offsets
        m=np.bincount(inv,v)/np.bincount(inv);v=v-m[inv]+rng.permutation(m)[inv]
    f=grid(np.ptp(t));p=gls(t,v,f);j=p.argmax();fb=f[j]
    ff=np.linspace(fb-0.15/np.ptp(t),fb+0.15/np.ptp(t),40);ff=ff[ff>0];pp=gls(t,v,ff);fb=ff[pp.argmax()];pb=pp.max()
    m=(abs(f-fb)>1/np.ptp(t))&(abs(f-fb*1.0)>0);p2=p[m].max() if m.any() else 0; f2=f[m][p[m].argmax()] if m.any() else 0
    A=np.c_[np.ones(len(t)),np.cos(2*np.pi*fb*t),np.sin(2*np.pi*fb*t)];c=np.linalg.lstsq(A,v,rcond=None)[0]
    r=v-A@c
    ph=np.sort((t*fb)%1);gap=np.diff(np.r_[ph,ph[0]+1]).max()
    return u,1/fb,pb,p2,1/f2 if f2 else 0,np.hypot(c[1],c[2]),c[0],r.std()*np.sqrt(len(t)/max(1,len(t)-5)),gap,len(uk),len(t)
def job(a): 
    u,s=a;return run(u,None if s<0 else np.random.default_rng(s))
if __name__=='__main__':
    q=D[(D.nn>=7)&(D.dv>45)].copy()
    # not driven by one night: spread remains after dropping the most extreme night
    keep=[]
    for u in q.uid:
        t,v,d=V[u];k=nights(t,v);m=np.array([np.median(v[k==x]) for x in np.unique(k)]);i=abs(m-np.median(m)).argmax();keep.append(np.ptp(np.delete(m,i)))
    q['dv2']=keep;q=q[q.dv2>35];print(len(q),flush=True)
    C='uid P pw p2 P2 K gam rms gap nn nexp'.split()
    null=sys.argv[1]=='null'
    us=list(q.uid)
    if null: us=list(np.random.default_rng(1).choice(us,500,replace=False))
    t0=time.time()
    with Pool(2) as p:R=p.map(job,[(u,i if null else -1) for i,u in enumerate(us)],chunksize=20)
    R=pd.DataFrame(R,columns=C);R=R.merge(q[['uid','ra','dec','gp','teff','logg','feh','dv','dv2','intra','dmad','span']],on='uid')
    R['fm']=1.0361e-7*R.K**3*R.P;R.to_csv('per_null.csv' if null else 'per.csv',index=False);print('done',time.time()-t0,len(R))
