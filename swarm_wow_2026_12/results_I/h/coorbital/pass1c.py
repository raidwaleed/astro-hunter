import sys,numpy as np,pandas as pd,json,time
from common import *
pl,T,part,seed=sys.argv[1],float(sys.argv[2]),sys.argv[3],int(sys.argv[4]); scr=part=='null'
t=pd.read_parquet(D+('sel_b.parquet' if part=='band' else 'sel.parquet'));t=t[t.pl==('B'+pl if part=='band' else pl)].reset_index(drop=True);EP=2461200.5
r=np.radians;M=r(t.ma)+np.sqrt(GMS/t.a**3)*(EP-t.epoch)
if scr: M=pd.Series(np.random.default_rng(seed).uniform(0,2*np.pi,len(t)))
x=el2xv(t.a.values,t.e.values,r(t.i.values),r(t.om.values),r(t.w.values),M.values)
if scr is False and part=='fix':
    fx=json.load(open(D+'fix.json'));k=t.pdes.isin(fx.keys()).values;t=t[k].reset_index(drop=True);x=np.array([fx[p] for p in t.pdes])
P=json.load(open(D+f'planets_{EP}.json'));names=['sun','mer','ven','emb','mar','jup','sat','ura','nep']
ip={'V':2,'E':3,'M':4}[pl]
def run(sgn):
    s=rebound.Simulation();s.G=1;s.integrator='mercurius';s.dt=sgn*4.0
    for n in names: s.add(m=GM[n],x=P[n][0],y=P[n][1],z=P[n][2],vx=P[n][3],vy=P[n][4],vz=P[n][5])
    S=np.array(P['sun'])
    for q in x+S: s.add(m=0,x=q[0],y=q[1],z=q[2],vx=q[3],vy=q[4],vz=q[5])
    s.N_active=len(names);s.testparticle_type=0;s.move_to_com()
    st=180.;nt=int(T*365.25/st);out=np.empty((nt+1,len(x)),np.float32);A=out.copy()
    buf=np.empty((s.N,3));bv=np.empty((s.N,3))
    for k in range(nt+1):
        s.integrate(sgn*k*st,exact_finish_time=1);s.serialize_particle_data(xyz=buf,vxvyvz=bv)
        X=np.hstack([buf,bv]);X=X-X[0];l,a,e=lam_a(X[1:]);out[k]=(l[len(names)-1:]-l[ip-1])%360;A[k]=a[len(names)-1:]
    return out,A
t0=time.time();f,af=run(1);print('fwd',time.time()-t0,flush=True);b,ab=run(-1)
d=np.vstack([b[::-1],f[1:]]);A=np.vstack([ab[::-1],af[1:]]);yr=(np.arange(len(d))-(len(b)-1))*180/365.25
R=[classify(d[:,j],yr) for j in range(len(x))]
c=pd.DataFrame(R,columns=['type','t0','t1','lo','hi','nrev','brack']);t=pd.concat([t,c],axis=1)
t.to_parquet(D+f'p1_{pl}_{part}.parquet');np.savez_compressed(D+f'ts_{pl}_{part}.npz',d=d[::4],yr=yr[::4])
print(time.time()-t0,t.type.value_counts().to_dict())
