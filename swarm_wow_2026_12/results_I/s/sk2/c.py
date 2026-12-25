import sys;from sim import *
import pandas as pd
# C: pair D_SH back in time, clones plus unrelated look-alike pairs
Y=3000.;jd=2461200.5
d=pd.read_parquet(W+'/../../shared/sbdb.parquet',columns=['full_name','pdes','class','epoch','e','a','q','i','om','w','tp','sigma_a','condition_code','H'])
for c in ['epoch','e','a','q','i','om','w','tp','sigma_a']: d[c]=pd.to_numeric(d[c],errors='coerce')
m=(d.a.between(2.2,3.1))&(d.e.between(.70,.85))&(d.i<20)&(d.sigma_a<1e-3)&(d.epoch==jd)
s=d[m];print('controls',len(s),flush=True);D=np.pi/180
xc=[el2xv(r.q,r.e,r.i*D,r.om*D,r.w*D,r.tp,jd) for r in s.itertuples()]
def at(f,n,seed):
    t,x=clones(f,n,seed);pl=planets(t);S=build(pl,x);S.integrator='ias15';S.integrate((jd-t))
    c=S.particles[0];return [np.array([p.x-c.x,p.y-c.y,p.z-c.z,p.vx-c.vx,p.vy-c.vy,p.vz-c.vz]) for p in list(S.particles)[S.N_active:]]
n=20;A=at('P202420OC2.json',n,1);B=at('201520DA54.json',n,2);C169=at('169P.json',0,3)
xs=A+B+C169+xc;pl=planets(jd);me,mm=GM['ear'],GM['moo'];pl['ear']=(me*pl['ear']+mm*pl['moo'])/(me+mm);GM['ear']=me+mm;del pl['moo']
S=build(pl,xs);S.integrator='mercurius' if 0 else 'ias15';na=S.N_active
T=np.arange(0,Y+1,40.);E=np.zeros((len(T),len(xs),5));c0=time.time()
for j,t in enumerate(T):
    S.integrate(-t*365.25)
    for k in range(len(xs)):
        o=S.particles[na+k].orbit(primary=S.particles[0]);E[j,k]=o.a*(1-o.e),o.e,o.inc,o.Omega,o.omega
    if j%3==0: print(j,time.time()-c0,flush=True);np.savez(W+'/C.npz',T=T[:j+1],E=E[:j+1],n=n,names=s.full_name.to_numpy(str),des=s.pdes.to_numpy(str))
np.savez(W+'/C.npz',T=T,E=E,n=n,names=s.full_name.to_numpy(str),des=s.pdes.to_numpy(str))
