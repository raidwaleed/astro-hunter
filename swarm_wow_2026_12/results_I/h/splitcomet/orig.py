# original (barycentric, at ~200 au inbound) period of a comet from JPL covariance clones
import json,sys,numpy as np,rebound,subprocess,os
GM=0.01720209895**2;P=json.load(open('planets.json'))
m={'1':1/6023600.,'2':1/408523.71,'3':1/328900.56,'4':1/3098708.,'5':1/1047.3486,'6':1/3497.898,'7':1/22902.98,'8':1/19412.24}
def load(s):
    f='dl/'+s.replace(' ','_').replace('/','_')+'.json'
    import time
    for t in range(6):
        try:
            if 'orbit' in json.load(open(f)): break
        except Exception: pass
        subprocess.run(['curl','-s','--max-time','40','-G','https://ssd-api.jpl.nasa.gov/sbdb.api','--data-urlencode','sstr='+s,'-d','cov=mat&full-prec=true','-o',f]);time.sleep(1+t)
    return json.load(open(f))
def clones(s,n,seed=0):
    o=load(s)['orbit'];c=o.get('covariance')
    get=lambda L:{x['name']:float(x['value']) for x in L if x['value'] is not None}
    if not c: 
        E=get(o['elements']);return np.array([[E['e'],E['q'],E['tp'],E['om'],E['w'],E['i']]]),float(o['epoch'])
    lab=c['labels'];E=get(c.get('elements') or o['elements'])
    E['node']=E.get('node',E.get('om'));E['peri']=E.get('peri',E.get('w'))
    for p in o.get('model_pars',[]): E[p['name']]=float(p['value'])
    mu=np.array([E.get(l,0) for l in lab]);C=np.array(c['data'],float)
    X=np.vstack([mu,np.random.default_rng(seed).multivariate_normal(mu,C,size=n,method='eigh')])
    ix=[lab.index(k) for k in ['e','q','tp','node','peri','i']]
    return X[:,ix],float(c.get('epoch') or o['epoch'])
def base():
    sim=rebound.Simulation();sim.G=GM;x=P['10'];sim.add(m=1+m['1'],x=x[0],y=x[1],z=x[2],vx=x[3],vy=x[4],vz=x[5])
    for b in '2345678':x=P[b];sim.add(m=m[b],x=x[0],y=x[1],z=x[2],vx=x[3],vy=x[4],vz=x[5])
    sim.N_active=8;sim.integrator='ias15';return sim
def addc(sim,X,ep):
    for e,q,tp,om,w,i in X:
        t=sim.t+2461400.5
        sim.add(primary=sim.particles[0],m=0,a=q/(1-e),e=e,inc=np.radians(i),Omega=np.radians(om),omega=np.radians(w),M=np.sqrt(GM/abs(q/(1-e))**3)*(t-tp))
    sim.N_active=8
if __name__=='__main__':
    for s in sys.argv[2:]:
        X,ep=clones(s,int(sys.argv[1]));X=X[np.abs(X[:,0]-1)>1e-9]
        sim=base();sim.integrate(ep-2461400.5);addc(sim,X,ep);sim.integrate(sim.t-365.25*250)
        com=sim.com(last=8);r=[];O=[p.orbit(primary=com) for p in sim.particles[8:]]
        ia=np.array([1/o.a for o in O]);b=ia>0;PP=np.where(b,np.abs(ia)**-1.5,np.nan)
        yr=1858.88+(X[0,2]-2400000.5)/365.25
        print(s,'tp',round(yr,2),'1/a_orig',ia[0].round(6),'sd',ia[1:].std().round(6),'P_orig nominal',PP[0].round(1),'68%',np.nanpercentile(PP,[16,84]).round(1),'bound',b.mean().round(2),'nominal ang',np.degrees([O[0].inc,O[0].Omega,O[0].omega]).round(2),'q',round(O[0].a*(1-O[0].e),4),flush=True)
