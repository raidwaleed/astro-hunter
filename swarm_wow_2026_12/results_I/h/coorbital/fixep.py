import sys,pandas as pd,json
from common import *
EP=2461200.5;t=pd.read_parquet(D+'sel.parquet');o=t[t.epoch!=EP].copy()
P=json.load(open(D+f'planets_{EP}.json'));names=['sun','mer','ven','emb','mar','jup','sat','ura','nep'];r=np.radians
s=rebound.Simulation();s.integrator='ias15'
for n in names: s.add(m=GM[n],**dict(zip(['x','y','z','vx','vy','vz'],P[n])))
ps={}
for ep in sorted(o.epoch.unique(),reverse=True):
    s.integrate(ep-EP);ps[ep]=[(p.m,p.x,p.y,p.z,p.vx,p.vy,p.vz) for p in s.particles]
xs={}
for ep,g in o.groupby('epoch'):
    q=el2xv(g.a.values,g.e.values,r(g.i.values),r(g.om.values),r(g.w.values),r(g.ma.values))
    s=rebound.Simulation();s.integrator='ias15'
    for p in ps[ep]: s.add(m=p[0],x=p[1],y=p[2],z=p[3],vx=p[4],vy=p[5],vz=p[6])
    S=s.particles[0]
    for y in q: s.add(m=0,x=y[0]+S.x,y=y[1]+S.y,z=y[2]+S.z,vx=y[3]+S.vx,vy=y[4]+S.vy,vz=y[5]+S.vz)
    s.N_active=9;s.t=ep-EP;s.integrate(0)
    for k,d in enumerate(g.pdes): p=s.particles[9+k];S=s.particles[0];xs[d]=[p.x-S.x,p.y-S.y,p.z-S.z,p.vx-S.vx,p.vy-S.vy,p.vz-S.vz]
json.dump(xs,open(D+'fix.json','w'));print(len(xs))
