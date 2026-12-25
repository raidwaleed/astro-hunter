import sys,pandas as pd,numpy as np,time,os
from integ import *
f,lo,hi,T,n,tag=sys.argv[1],float(sys.argv[2]),float(sys.argv[3]),float(sys.argv[4]),int(sys.argv[5]),sys.argv[6]
d=pd.read_csv(f+'.csv'); d=d[(d.sigma_a/d.a<0.01)&(d.q>=lo)&(d.q<hi)].reset_index(drop=True)
if os.environ.get('MAXN'): d=d.head(int(os.environ['MAXN']))
S=[]
for r in d.itertuples():
    M=r.ma if r.ma==r.ma else np.degrees(np.sqrt(K/r.a**3)*(r.epoch-r.tp))
    x=el2st(r.a,r.e,r.i,r.om,r.w,M)
    sim,sun=base(T0)
    if r.epoch!=T0:
        sim.integrator='ias15'; sim.integrate((r.epoch-T0)/D)
        p=sim.particles[0]; b=np.array([p.x,p.y,p.z,p.vx,p.vy,p.vz])  # inner barycentre used for the sun
        v=x+b; sim.add(x=v[0],y=v[1],z=v[2],vx=v[3],vy=v[4],vz=v[5]); sim.integrate(0)
        p=sim.particles[5]; S.append([p.x,p.y,p.z,p.vx,p.vy,p.vz])
    else: S.append(x+sun)
sim,_=base(T0); out,w=run(S,sim,T,n,dt=float(os.environ['DT']) if os.environ.get('DT') else None)
np.save(f'scr_{tag}.npy',out.astype('f8')); d.to_csv(f'scr_{tag}.csv',index=False); print(tag,len(d),'wall',w,flush=True)
