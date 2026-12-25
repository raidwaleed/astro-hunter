"""TIC 277565268: joint frequencies over all sectors, 2f test, splitting errors, raw-aperture check"""
from vet2 import *
I=pd.read_csv('idxs.csv');I=I[I.tic==277565268];fs=I.file.tolist()
with ThreadPoolExecutor(4) as ex: B=list(ex.map(fetch,fs))
P=1.096021;fo=1/P;R=[]
for b,s in zip(B,I.sector):
    t,y,h=load(b);t,r,_=clean(t,y,P)
    K1=[k for k in range(-5,8)];K2=list(range(-6,7))
    f1=9.7468-0.0032*0;f2=2*f1
    # fit f1 offset, f2 offset and forb free: grid-less Gauss-Newton with linked comb
    F=lambda p:np.array([p[0]+k*p[2] for k in K1]+[p[1]+k*p[2] for k in K2]+[38.987,38.075,39.899])
    p=np.array([9.7468,19.4936,fo]);tm=t.mean();n=len(F(p))
    for it in range(8):
        f=F(p);C=np.cos(2*np.pi*np.outer(t-tm,f));S=np.sin(2*np.pi*np.outer(t-tm,f));M=np.c_[C,S];c=LS(M,r)[0]
        dd=2*np.pi*(t-tm)[:,None]*(-S*c[:n]+C*c[n:])
        J=np.c_[dd[:,:13].sum(1),dd[:,13:26].sum(1),dd[:,:13]@np.array(K1)+dd[:,13:26]@np.array(K2)]
        X=np.c_[M,J];q=LS(X,r)[0];p=p+q[-3:]
    e=r-X@q;cov=np.linalg.inv(X.T@X)*np.var(e)*6  # x6: correlated noise allowance
    er=np.sqrt(np.diag(cov))[-3:];A=np.hypot(c[:n],c[n:])
    print('S%d f1=%.5f+-%.5f f2-2f1=%+.5f+-%.5f split/forb-1=%+.5f+-%.5f  A(9.747)=%.3f A(19.49)=%.3f A(20.41)=%.3f rms=%.2f'%(s,p[0],er[0],p[1]-2*p[0],np.hypot(er[1],2*er[0]),p[2]/fo-1,er[2]/fo,A[5]*1e3,A[13+6]*1e3,A[13+7]*1e3,e.std()*1e3),'crowd',round(load(b)[2]['crowd'],3),flush=True)
