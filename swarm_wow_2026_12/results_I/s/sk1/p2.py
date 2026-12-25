import re,sys,numpy as np
src=open('integ.py').read().split('res={}')[0]
sys.argv=['x','C2026P2','50','0','ias15','8','3'];exec(src)
print('sigma check',X[1:].std(0)[:3])
at=K*K*(1+(1/np.array(GM)).sum())
for GRmode in (0,):
  for sg in (-1,1):
    sim=rebound.Simulation();sim.G=K*K
    for m,k in [(1,'10')]+[(1/GM[k-1],str(k)) for k in range(1,9)]: sim.add(m=m,**dict(zip(['x','y','z','vx','vy','vz'],P[k])))
    sim.N_active=9
    for s in S: sim.add(m=0,**dict(zip(['x','y','z','vx','vy','vz'],s+sun)))
    sim.move_to_com();sim.integrator='ias15';sim.dt=sg*2
    def inv():
        a=np.zeros((sim.N,3));v=np.zeros((sim.N,3));sim.serialize_particle_data(xyz=a,vxvyvz=v)
        R=np.linalg.norm(a[9:],axis=1);return a,2/R-(v[9:]**2).sum(1)/at,R
    if sg>0:
        best=np.full(N,9.);tb=np.zeros(N)
        for t in np.arange(0,1500,.5):
            sim.integrate(t);a,_,_=inv();d=np.linalg.norm(a[9:]-a[5],axis=1);u=d<best;best[u]=d[u];tb[u]=t
        from astropy.time import Time
        print('Jup CA nominal',best[0],Time(ep+tb[0],format='jd').iso,'clones',best.min(),best.max())
    for r in (100,250):
        while inv()[2].min()<r: sim.integrate(sim.t+sg*2000)
        a,ia,R=inv();print('orig' if sg<0 else 'future','r>',r,'1/a nominal %.1fe-6 mean %.1f sd %.1f'%(ia[0]*1e6,ia.mean()*1e6,ia.std()*1e6),'frac hyperbolic',(ia<0).mean(),'vinf',np.sqrt(max(0,-ia[0]*at))*1731.4568,flush=True)
