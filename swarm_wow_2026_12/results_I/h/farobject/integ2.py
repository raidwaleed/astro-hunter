import json,rebound,numpy as np
from fit import *;from net import planets
F=fit([tuple(r) for r in json.load(open('de92_rows.json'))]);X=cl(F,49);ep=2461100.5
P=planets(ep);GM=[GMs*(1+1/6023600+1/408523.7+1/328900.6+1/3098708),GMs/1047.348644,GMs/3497.9018,GMs/22902.98,GMs/19412.26]
sim=rebound.Simulation()
for m,p in zip(GM,P): sim.add(m=m,x=p[0],y=p[1],z=p[2],vx=p[3],vy=p[4],vz=p[5])
for x in X:
    a,e,q,i,om,w,r=rv2el(x[:3,None],x[3:,None]);c=(1-r/a)/e;E=np.arctan2((x[:3]@x[3:])/np.sqrt(GMall*a)/e,c);M=E-e*np.sin(E)
    R,V=el2rv(q,e,*np.radians([i,om,w]),(ep-F['ep'])+M/np.sqrt(GMall/a**3),GM=GMall);sim.add(m=0,x=R[0,0],y=R[1,0],z=R[2,0],vx=V[0,0],vy=V[1,0],vz=V[2,0])
sim.move_to_com();sim.N_active=5;sim.integrator='whfast';sim.dt=146.1
N=5+len(X);b=np.zeros((N,3));v=np.zeros((N,3));L=[]
for t in np.arange(0,4.0001e6,2e4)*365.25:
    sim.integrate(t,exact_finish_time=0);sim.synchronize();sim.serialize_particle_data(xyz=b,vxvyvz=v);E=rv2el(b[5:].T,v[5:].T);L.append([E[0],E[2],E[3]]);np.save('de92_int.npy',np.array(L))
