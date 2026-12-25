"""python3 vet.py TIC P [maxsec]: per-sector and joint multiplet test, amplitude/phase against orbital phase"""
import sys,pandas as pd,json
from core import *
from concurrent.futures import ThreadPoolExecutor
def joint(t,y,F,refine=8):
    F=np.array(F,float);tm=t.mean()
    for _ in range(refine+1):
        M=np.concatenate([[np.cos(2*np.pi*q*(t-tm)),np.sin(2*np.pi*q*(t-tm))] for q in F]).T
        n=len(F);co=LS(M,y)[0]
        if _==refine: break
        D=np.array([2*np.pi*(t-tm)*(-co[2*q]*M[:,2*q+1]+co[2*q+1]*M[:,2*q]) for q in range(n)]).T
        F=F+np.clip(LS(np.c_[M,D],y)[0][2*n:],-.1/(t[-1]-t[0]),.1/(t[-1]-t[0]))
    r=y-M@co;return F,co,r
def errf(T,N,sig,a): return np.sqrt(6/N)*sig/np.pi/T/a
def main(tic,P,mx=6,bins=10):
    i=pd.read_csv('idxs.csv');i=i[i.tic==tic]
    fs=i.file.tolist();print('TIC',tic,'P',P,'sectors',i.sector.tolist())
    if len(fs)>mx: fs=[fs[int(k)] for k in np.linspace(0,len(fs)-1,mx)]
    with ThreadPoolExecutor(4) as ex: B=list(ex.map(fetch,fs))
    T0=None;Y=[]
    for q,b in zip(fs,B):
        t,y,h=load(b);
        if T0 is None: print(h); T0=t[0]
        Y.append((t,y))
    # refine P jointly on raw curve
    t=np.concatenate([a for a,b in Y]);y=np.concatenate([b-np.median(b) for a,b in Y]);T=t[-1]-t[0]
    def cost(p,K=6):
        s=slice(None,None,11);M=harm(t[s],p,y[s],K);return np.var(y[s]-M@LS(M,y[s])[0])
    ps=[refineP(a,b,P) for a,b in Y];P1=np.median(ps);w=.1*P1**2/27
    for span in (min(w,3e-3*P1),):
        g=P1+np.arange(-span,span,.08*P1**2/T); g=g if len(g)<1500 else np.linspace(-span,span,1500)+P1
        P1=g[np.argmin([cost(p) for p in g])]
    fo=1/P1;print('P joint',P1,'per sector',np.round(ps,5))
    s=slice(None,None,3);K=12;M=harm(t,P1,y,K);c=LS(M,y)[0];ph=(np.arange(200)/200);C=harm(ph*P1,P1,ph,K)@c
    p0=ph[np.argmin(C)];print('primary min phase0 T=',p0*P1,' curve(20):',np.round(C[((ph[::10]+p0)*200).astype(int)%200]*1e3,1).tolist())
    al=[]
    for (a,b),q in zip(Y,fs):
        tt,r,_=clean(a,b,P1);pk,T,sg=peaks(tt,r,P1);S,m,p,pr=pval(pk,fo,T);al.append((tt,r,pk,T))
        print(q[18:24],'n',len(pk),'S',round(S,1),'m',m,'p',round(p,4),[(round(u[0],3),round(u[1]*1e3,3),round(u[2],1),round((u[0]/fo)%1,2)) for u in pk[:9]])
        for u in pr[:12]:
            f=pk[:,0];i_=np.argmin(abs(f-u[0]));j=np.argmin(abs(f-u[0]-u[1]*fo));e=np.hypot(errf(T,len(tt)/3,sg*1.5,pk[i_,1]),errf(T,len(tt)/3,sg*1.5,pk[j,1]))
            print('    %.3f + %d forb: diff/forb-k=%.5f+-%.5f ratio %.2f'%(u[0],u[1],(f[j]-f[i_])/fo-u[1],e/fo,u[2]))
    return P1,p0,al,Y
def phase(al,P,p0,f0,Y,nb=10,others=()):
    """complex amplitude of f0 in orbital-phase bins, each sector apart, others prewhitened"""
    for tt,r,pk,T in al:
        fr=[f for f in pk[:,0] if min(abs(abs(f-f0)*P-k) for k in range(0,7))*1/P>.4/T]
        if fr: r=r-0+0; F,co,_=joint(tt,r,fr+[f0+k/P for k in (-3,-2,-1,0,1,2,3)],0); n=len(fr);M=np.concatenate([[np.cos(2*np.pi*q*(tt-tt.mean())),np.sin(2*np.pi*q*(tt-tt.mean()))] for q in fr]).T;r=r-M@co[:2*n]
        b=(((tt/P-p0)%1)*nb).astype(int);A=[]
        e=np.std(r)
        for k in range(nb):
            m=b==k;Q=np.c_[np.cos(2*np.pi*f0*tt[m]),np.sin(2*np.pi*f0*tt[m])];c=LS(Q,r[m])[0];A.append(c[0]-1j*c[1])
        A=np.array(A);k=np.argmax(abs(A));ph=np.degrees(np.angle(A/A[k]))
        print('  f0 %.4f amp(ppm)'%f0,np.round(abs(A)*1e6).astype(int).tolist(),'+-%d'%(e*np.sqrt(2*nb/len(tt))*1e6),'phase',np.round(ph).astype(int).tolist())
if __name__=='__main__':
    P1,p0,al,Y=main(int(sys.argv[1]),float(sys.argv[2]),int(sys.argv[3]) if len(sys.argv)>3 else 4)
    f=[float(x) for x in sys.argv[4:]] or list(al[0][2][:4,0])
    for q in f:
        # snap to nearest detected peak
        phase(al,P1,p0,q,Y)
