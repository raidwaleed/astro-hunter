import rebound,numpy as np,planets,time
K=0.01720209895**2; D=365.25
T0=2461200.5
MSUN=1+1/6023600+1/408523.71+1/328900.56+1/3098708  # Sun+inner planets
MG=[1/1047.3486,1/3497.898,1/22902.98,1/19412.24]
def base(jd,inner=False):
    s=planets.get(jd); sim=rebound.Simulation(); sim.G=K*D*D
    m={'10':1.,'1':1/6023600,'2':1/408523.71,'3':1/328900.56,'4':1/3098708,'5':MG[0],'6':MG[1],'7':MG[2],'8':MG[3]}
    st={b:np.array(v)*np.array([1,1,1,D,D,D]) for b,v in s.items()}
    sun=st['10'].copy()
    ks=['10','1','2','3','4'] if not inner else []
    if inner: bodies=[(m[b],st[b]) for b in ['10','1','2','3','4','5','6','7','8']]
    else:
        M=sum(m[b] for b in ks); bodies=[(M,sum(m[b]*st[b] for b in ks)/M)]+[(m[b],st[b]) for b in '5678']
    for mm,v in bodies: sim.add(m=mm,x=v[0],y=v[1],z=v[2],vx=v[3],vy=v[4],vz=v[5])
    sim.N_active=sim.N; return sim,sun
def el2st(a,e,i,om,w,M):
    """heliocentric elements(deg, au) -> state au, au/yr, GM=Sun only. a<0 ok"""
    mu=K*D*D; r=np.radians; E=0
    if e<1:
        M=(r(M)+np.pi)%(2*np.pi)-np.pi; E=M if e<.8 else np.pi*np.sign(M or 1)
        for _ in range(200):
            dE=(E-e*np.sin(E)-M)/(1-e*np.cos(E)); E-=dE
            if abs(dE)<1e-14: break
        f=2*np.arctan2(np.sqrt(1+e)*np.sin(E/2),np.sqrt(1-e)*np.cos(E/2))
    else: raise ValueError
    p=a*(1-e*e); R=p/(1+e*np.cos(f)); c,s=np.cos(f),np.sin(f); h=np.sqrt(mu/p)
    P=np.array([R*c,R*s,0]); V=np.array([-h*s,h*(e+c),0])
    O,I,W=r(om),r(i),r(w); cO,sO,cI,sI,cW,sW=np.cos(O),np.sin(O),np.cos(I),np.sin(I),np.cos(W),np.sin(W)
    Q=np.array([[cO*cW-sO*sW*cI,-cO*sW-sO*cW*cI,sO*sI],[sO*cW+cO*sW*cI,-sO*sW+cO*cW*cI,-cO*sI],[sW*sI,cW*sI,cI]])
    return np.r_[Q@P,Q@V]
def run(states,sim,tend,nout,maxwall=1e9,dt=None):
    """states barycentric N x6 at the sim epoch -> array [nout+1, 5+N, 6]"""
    for v in states: sim.add(x=v[0],y=v[1],z=v[2],vx=v[3],vy=v[4],vz=v[5])
    sim.integrator='ias15'
    if dt: sim.integrator='whfast'; sim.dt=dt*np.sign(tend); sim.ri_whfast.safe_mode=0
    ex=0 if dt else 1
    out=np.full((nout+1,sim.N,6),np.nan); t0=time.time(); tt=np.zeros(nout+1)
    buf=np.zeros((sim.N,6))
    for k,t in enumerate(np.linspace(0,tend,nout+1)):
        sim.integrate(t,exact_finish_time=ex); sim.synchronize(); tt[k]=sim.t; sim.serialize_particle_data(xyzvxvyvz=buf); out[k]=buf
        if time.time()-t0>maxwall: print('WALL',t,flush=True); break
    sim.synchronize(); run.t=tt
    return out,time.time()-t0
def elems(X,cen,M):
    """X [...,6], central state cen, mass M -> a,e,i,Om,w,Mean (rad)"""
    mu=K*D*D*M; d=X-cen; r=d[...,:3]; v=d[...,3:]; R=np.linalg.norm(r,axis=-1); v2=(v*v).sum(-1); a=1/(2/R-v2/mu)
    h=np.cross(r,v); H=np.linalg.norm(h,axis=-1); ev=np.cross(v,h)/mu-r/R[...,None]; e=np.linalg.norm(ev,axis=-1)
    i=np.arccos(h[...,2]/H); Om=np.arctan2(h[...,0],-h[...,1]); n=np.stack([np.cos(Om),np.sin(Om),0*Om],-1)
    w=np.arctan2((np.cross(n,ev)*h).sum(-1)/H,(n*ev).sum(-1)); rv=(r*v).sum(-1)
    with np.errstate(all='ignore'):
        eE=np.arctan2(rv/np.sqrt(mu*a),1-R/a); Ma=eE-e*np.sin(eE)
    return a,e,i,Om,w,Ma
