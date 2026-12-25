import sys,rebound,numpy as np
from clones import *
des,n,T,seed=sys.argv[1],int(sys.argv[2]),float(sys.argv[3])*1e6,1
ep,P,R,V,okf=draw(des,n,seed)
GM=[GMs*(1+1/6023600+1/408523.7+1/328900.6+1/3098708),GMs/1047.348644,GMs/3497.9018,GMs/22902.98,GMs/19412.26]
sim=rebound.Simulation();sim.G=1
for m,p in zip(GM,P): sim.add(m=m,x=p[0],y=p[1],z=p[2],vx=p[3],vy=p[4],vz=p[5])
sim.move_to_com()
c=[0]*6
for r,v in zip(R,V): sim.add(m=0,x=r[0],y=r[1],z=r[2],vx=v[0],vy=v[1],vz=v[2])
sim.N_active=5;sim.integrator='whfast';sim.dt=0.4*365.25
try: sim.integrator.safe_mode=0
except Exception:
    try: sim.ri_whfast.safe_mode=0
    except Exception as e: print(e)
N=int(min(4000,T/250));ts=np.linspace(0,T*365.25,N);N_=len(R)
out=np.zeros((N,N_,6),'f4');nep=np.zeros((N,3),'f4');buf=np.zeros((5+N_,3));bv=np.zeros((5+N_,3))
sgn=-1 if len(sys.argv)>4 and sys.argv[4]=='back' else 1
sim.dt*=sgn
for k,t in enumerate(ts):
    sim.integrate(sgn*t,exact_finish_time=0)
    sim.synchronize() if hasattr(sim,'synchronize') else sim.integrator_synchronize()
    sim.serialize_particle_data(xyz=buf,vxvyvz=bv)
    a,e,q,i,om,w,r=rv2el(buf[5:].T,bv[5:].T)
    # mean longitude
    cosE=(1-r/a)/e;rv=(buf[5:]*bv[5:]).sum(1);E=np.arctan2(rv/np.sqrt(GMall*a),1-r/a);M=E-e*np.sin(E)
    out[k]=np.array([a,e,i,om,w,np.degrees(M)%360]).T
    aa,ee,_,_,oo,ww,rr=rv2el(buf[4:5].T,bv[4:5].T);rvn=(buf[4]*bv[4]).sum();En=np.arctan2(rvn/np.sqrt(GMall*aa),1-rr/aa);Mn=En-ee*np.sin(En)
    nep[k]=[aa[0],(oo+ww+np.degrees(Mn))[0]%360,(oo+ww)[0]%360]
np.savez_compressed(f'int/{des.replace(" ","")}{"_b" if sgn<0 else ""}.npz',t=ts/365.25,out=out,nep=nep,okf=okf)
print(des,'done',N_,okf)
