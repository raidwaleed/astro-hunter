# own code: clones from JPL covariance, rebound; saves barycentric + helio states
import json,sys,numpy as np,rebound,time
name,N,T,integ,npl,seed=sys.argv[1],int(sys.argv[2]),float(sys.argv[3]),sys.argv[4],int(sys.argv[5]),int(sys.argv[6])
null=float(sys.argv[7]) if len(sys.argv)>7 else 0
K=0.01720209895; GM=[6023600,408523.71,328900.56,3098708,1047.3486,3497.898,22902.98,19412.24]
rng=np.random.default_rng(seed)
o=json.load(open(name+'.json'))['orbit'];c=o['covariance'];ep=float(c['epoch'])
el={e['name']:float(e['value']) for e in (c.get('elements') or o['elements'])}
lab=c['labels'];key={'node':'om','peri':'w'}
mu=np.array([el[key.get(l,l)] for l in lab]);C=np.array(c['data'],float)
X=np.vstack([mu,rng.multivariate_normal(mu,C,N-1,method='eigh')]) if N>1 else mu[None]
P=json.load(open('planets.json'))[str(ep)]
def el2xv(e,q,tp,Om,w,i):
    Om,w,i=np.radians([Om,w,i]);a=q/(1-e);n=K/abs(a)**1.5;M=n*(ep-tp)
    if e<1:
        E=M+e*np.sin(M) if abs(M)>.5 else (6*M)**(1/3.) if False else np.sign(M)*min(np.pi,abs(M)+.8)
        for _ in range(200):
            d=(E-e*np.sin(E)-M)/(1-e*np.cos(E));E-=np.clip(d,-.5,.5)
        x=a*(np.cos(E)-e);y=a*np.sqrt(1-e*e)*np.sin(E);r=a*(1-e*np.cos(E))
        vx=-np.sin(E)*n*a*a/r;vy=np.sqrt(1-e*e)*np.cos(E)*n*a*a/r
    p=np.array([np.cos(Om)*np.cos(w)-np.sin(Om)*np.sin(w)*np.cos(i),np.sin(Om)*np.cos(w)+np.cos(Om)*np.sin(w)*np.cos(i),np.sin(w)*np.sin(i)])
    Q=np.array([-np.cos(Om)*np.sin(w)-np.sin(Om)*np.cos(w)*np.cos(i),-np.sin(Om)*np.sin(w)+np.cos(Om)*np.cos(w)*np.cos(i),np.cos(w)*np.sin(i)])
    return np.r_[x*p+y*Q,vx*p+vy*Q]
S=[]
if name=="C2026P2" and N<0: pass
for r in X:
    d=dict(zip(lab,r))
    if null and len(S)>0:   # same e,i; a within +-null; random angles and phase
        a=mu[lab.index('q')]/(1-mu[lab.index('e')])*(1+null*rng.uniform(-1,1));d['e']=mu[lab.index('e')];d['i']=mu[lab.index('i')]
        d['q']=a*(1-d['e']);d['node'],d['peri']=rng.uniform(0,360,2);d['tp']=ep-rng.uniform(-.5,.5)*2*np.pi*a**1.5/K
    S.append(el2xv(d['e'],d['q'],d['tp'],d['node'],d['peri'],d['i']))
S=np.array(S);sun=np.array(P['10'])
res={}
for sg in (1,-1):
    sim=rebound.Simulation();sim.G=K*K;sim.t=0
    if npl==8: sim.add(m=1,**dict(zip(['x','y','z','vx','vy','vz'],sun)))
    else:
        m=np.r_[1,1/np.array(GM[:4])];s=np.array([sun]+[P[str(k)] for k in (1,2,3,4)]);b=(m[:,None]*s).sum(0)/m.sum()
        sim.add(m=m.sum(),**dict(zip(['x','y','z','vx','vy','vz'],b)))
    for k in (range(1,9) if npl==8 else range(5,9)): sim.add(m=1/GM[k-1],**dict(zip(['x','y','z','vx','vy','vz'],P[str(k)])))
    na=sim.N
    c0=np.array([sim.particles[0].xyz+sim.particles[0].vxyz]).ravel() if npl==8 else sun
    for s in S: sim.add(m=0,**dict(zip(['x','y','z','vx','vy','vz'],s+sun)))
    sim.N_active=na;sim.move_to_com();sim.integrator=integ
    sim.dt=sg*(5 if npl==8 else 60) if integ!='ias15' else sg*10
    tt=np.arange(0,T*365.25+1,5*365.25)[:];out=np.zeros((len(tt),na+N,6),np.float32 if False else float);w0=time.time()
    for j,t in enumerate(tt):
        sim.integrate(sg*t,exact_finish_time=1)
        a=np.zeros((sim.N,3));v=np.zeros((sim.N,3));sim.serialize_particle_data(xyz=a,vxvyvz=v);out[j]=np.c_[a,v]
    res[sg]=out;print(name,integ,npl,sg,'done',round(time.time()-w0),'s',flush=True)
tag=f'{name}_{integ}_{npl}_{N}'+('_null' if null else '')
np.savez_compressed(tag+'.npz',f=res[1],b=res[-1],na=na,npl=npl,ep=ep)
