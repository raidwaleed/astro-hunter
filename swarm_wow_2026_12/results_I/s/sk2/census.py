from sim import *
import pandas as pd
sg=int(sys.argv[1]);d=pd.read_parquet(W+'/../../shared/sbdb.parquet',columns=['full_name','pdes','epoch','e','a','q','i','om','w','tp','sigma_a','condition_code','H','data_arc'])
for c in ['epoch','e','a','q','i','om','w','tp','sigma_a','H','data_arc']: d[c]=pd.to_numeric(d[c],errors='coerce')
jd=2461200.5;s=d[d.a.between(1.506,1.541)&(d.epoch==jd)&(d.sigma_a<2e-4)];print(len(s),'of',d.a.between(1.506,1.541).sum(),flush=True);D=np.pi/180
xv=[el2xv(r.q,r.e,r.i*D,r.om*D,r.w*D,r.tp,jd) for r in s.itertuples()]
pl=planets(jd);me,mm=GM['ear'],GM['moo'];pl['ear']=(me*pl['ear']+mm*pl['moo'])/(me+mm);GM['ear']=me+mm;del pl['moo']
S=build(pl,xv);S.integrator='whfast';S.dt=3.*sg;S.ri_whfast.safe_mode=0;na=S.N_active
T=np.arange(0,4001,10.);th=np.zeros((len(T),len(xv)));A=np.zeros_like(th);c0=time.time()
for j,t in enumerate(T):
    S.integrate(sg*t*365.25,exact_finish_time=0);S.synchronize();p=S.particles;m=p[4].orbit(primary=p[0]).l
    for k in range(len(xv)):
        o=p[na+k].orbit(primary=p[0]);th[j,k]=np.degrees(o.l-m)%360;A[j,k]=o.a
    if j%50==0: print(j,time.time()-c0,flush=True)
np.savez(W+'/cen_%d.npz'%sg,T=T*sg,th=th,a=A,des=s.pdes.to_numpy(str),sig=s.sigma_a.to_numpy(),cc=s.condition_code.to_numpy(str),H=s.H.to_numpy(),arc=s.data_arc.to_numpy(),e=s.e.to_numpy(),i=s.i.to_numpy())
