import sys
import vet
from vet import *
def run(tic,P,f0,mx=6,ks=range(-4,5)):
    I=pd.read_csv('idxs.csv');I=I[I.tic==tic];fs=I.file.tolist();secs=I.sector.tolist()
    if len(fs)>mx: ix=[int(k) for k in np.linspace(0,len(fs)-1,mx)];fs=[fs[k] for k in ix];secs=[secs[k] for k in ix]
    with ThreadPoolExecutor(4) as ex: B=list(ex.map(fetch,fs))
    Y=[load(b) for b in B];h=Y[0][2];Y=[(a,b) for a,b,_ in Y]
    y0=[b-np.median(b) for a,b in Y];K=8
    # joint period: per sector refine then global grid
    pr=[refineP(a,b,P) for a,b in Y];
    t=np.concatenate([a for a,b in Y]);y=np.concatenate(y0);T=t[-1]-t[0];s=slice(None,None,25)
    def cost(p): M=harm(t[s],p,y[s],K);return np.var(y[s]-M@LS(M,y[s])[0])
    def gr(c,w,n): g=c+np.linspace(-w,w,n);v=[cost(p) for p in g];return g[int(np.argmin(v))]
    P1=gr(P,.004*P*min(1,1),41) if len(Y)==1 else P
    if len(Y)>1:
        st=.1*P*P/T;n=int(min(1201,2*.0015*P/st+1));P1=gr(P,st*n/2,n);P1=gr(P1,st,21)
    fo=1/P1
    print('\n=== TIC',tic,'sectors',I.sector.tolist(),'used',secs,'|',{k:(round(v,2) if v else v) for k,v in h.items()});print('P in',P,'joint',round(P1,6))
    M=harm(t,P1,y,10);c=LS(M,y)[0];ph=np.arange(400)/400;C=harm(ph*P1,P1,ph,10)@c;p0=ph[C.argmin()]
    print('curve from primary min, 20 phases (mmag-ish):',np.round(np.roll(C,-C.argmin())[::20]*1e3,1).tolist())
    allm=[]
    for (a,b),sec in zip(Y,secs):
        tt,r,_=clean(a,b,P1);pk,Ts,sg=peaks(tt,r,P1,nmax=25,snr=4.5);
        q=pk[np.abs((pk[:,0]-f0)/fo-np.round((pk[:,0]-f0)/fo))*fo<.45/Ts] if len(pk) else pk
        # free-frequency fit
        noise=None
        print('S%d T=%.1f rms %.2fmmag comb members (k:f:amp mmag:snr:dk):'%(sec,Ts,sg*1e3),'  '.join('%d:%.4f:%.3f:%.0f:%+.4f(%.4f)'%(round((u[0]-f0)/fo),u[0],u[1]*1e3,u[2],(u[0]-f0)/fo-round((u[0]-f0)/fo),np.sqrt(6/np.pi)*u[1]/u[2]/(np.pi*Ts*u[1])/fo) for u in q[np.argsort(q[:,0])]))
        print('     others:',' '.join('%.3f:%.2f:%.2f'%(u[0],u[1]*1e3,(u[0]/fo)%1) for u in pk if not any(u[0]==v[0] for v in q))[:260])
        # fixed comb fit with best base frequency
        oth=[u[0] for u in pk if not any(abs(u[0]-v[0])<1e-9 for v in q)]
        bas=f0+np.linspace(-.3,.3,13)/Ts;best=None
        for f in bas:
            F=[f+k*fo for k in ks if f+k*fo>2]+oth;M=np.concatenate([[np.cos(2*np.pi*x*tt),np.sin(2*np.pi*x*tt)] for x in F]).T;c=LS(M,r)[0];v=np.var(r-M@c)
            if best is None or v<best[0]: best=(v,f,c)
        v,f,c=best;kk=[k for k in ks if f+k*fo>2];n=len(kk);Z=c[0:2*n:2]-1j*c[1:2*n:2]
        x=(np.arange(20)/20);E=np.array([sum(z*np.exp(2j*np.pi*k*fo*(q+p0)*P1) for z,k in zip(Z,kk)) for q in x])
        A=abs(E);print('     fixed comb f0=%.4f amps'%f,' '.join('%d:%.3f'%(k,abs(z)*1e3) for k,z in zip(kk,Z)));print('     A(phase 0..0.95 from prim min) mmag',np.round(A*1e3,2).tolist());print('     pulsation phase (deg)',np.round(np.degrees(np.angle(E/E[A.argmax()]))).astype(int).tolist())
if __name__=='__main__':
    for a in sys.argv[1:]:
        t,P,f=a.split(',')
        try: run(int(t),float(P),float(f))
        except Exception as e: print('ERR',a,repr(e))
