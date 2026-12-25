import rebound,numpy as np,pandas as pd,json,sys,time
which,nyr=sys.argv[1],float(sys.argv[2]); pr=int(sys.argv[3]) if len(sys.argv)>3 else 0
d=pd.read_parquet('cand.parquet').reset_index(drop=True)
a=d.q/(1-d.e)
if which=='com': s=d[d.comet&(d.e<1)&(a<34)&(d.q>0.1)&d.w.notna()]
else:
    cc=pd.to_numeric(d.condition_code,errors='coerce'); h=((a>3.6)&(a<4.15)&(d.e<.4))
    s=d[(~d.comet)&(d.e<1)&(a<34)&(d.q>.1)&~h&(d.t_jup<3.02)&(cc<=7)]
s=s.copy(); T0=2461400.5
tp=s.tp.values
s=s[np.isfinite(tp)]; s=s.sort_values('epoch',ascending=False).reset_index(drop=True)
print(which,len(s),flush=True)
P=json.load(open('planets.json')); GM=0.01720209895**2
m={'1':1/6023600.,'2':1/408523.71,'3':1/328900.56,'4':1/3098708.,'5':1/1047.3486,'6':1/3497.898,'7':1/22902.98,'8':1/19412.24}
sim=rebound.Simulation(); sim.G=GM
x=P['10']; sim.add(m=1+m['1'],x=x[0],y=x[1],z=x[2],vx=x[3],vy=x[4],vz=x[5])
for b in '2345678':
    x=P[b]; sim.add(m=m[b],x=x[0],y=x[1],z=x[2],vx=x[3],vy=x[4],vz=x[5])
sim.N_active=8; sim.testparticle_type=0
sim.integrator='mercurius'; sim.dt=-4.0
n=len(s); ep=s.epoch.values; ts=np.arange(0,nyr+.1,4.0); E=np.full((len(ts),n,5),np.nan,np.float32)
k=0; idx=[]; t0=time.time()
def addup(tnow):
    global k
    ch=False
    while k<n and ep[k]-T0>=tnow-2.0:
        r=s.iloc[k]; aa=r.q/(1-r.e); mm=np.sqrt(GM/aa**3)
        M=(mm*((tnow+T0)-r.tp))
        sun=sim.particles[0]
        sim.add(primary=sun,m=0,a=aa,e=r.e,inc=np.radians(r.i),Omega=np.radians(r.om),omega=np.radians(r.w),M=M)
        k+=1; ch=True
    if ch:
        sim.N_active=8
def snap(j):
    N=sim.N; X=np.zeros((N,3));V=np.zeros((N,3)); sim.serialize_particle_data(xyz=X,vxvyvz=V)
    X=X-X[0];V=V-V[0];X=X[8:];V=V[8:]
    r=np.linalg.norm(X,axis=1);h=np.cross(X,V);mu=GM*(1+m['1'])
    ev=np.cross(V,h)/mu-X/r[:,None]; e=np.linalg.norm(ev,axis=1);hh=np.linalg.norm(h,axis=1)
    q=hh**2/mu/(1+e); 
    # store unit h (2 comps + sign via 3) compactly: q,e,i,om,w
    i=np.arccos(h[:,2]/hh); om=np.arctan2(h[:,0],-h[:,1]); 
    nx,ny=np.cos(om),np.sin(om)
    cw=(nx*ev[:,0]+ny*ev[:,1])/e; sw=np.einsum('ij,ij->i',np.cross(np.c_[nx,ny,0*nx],ev),h/hh[:,None])/e
    w=np.arctan2(sw,cw)
    E[j,:len(q)]=np.c_[q,e,i,om,w]
addup(0.0)
for j,ty in enumerate(ts):
    target=-ty*365.25
    while True:
        nxt=target
        if k<n and ep[k]-T0>target: nxt=max(target,ep[k]-T0)
        while sim.t>nxt+2.0:
            left=int(round((sim.t-nxt)/4.0))
            if left<=0: break
            sim.steps(left)
        addup(sim.t)
        if nxt<=target+1e-9 or (k>=n): 
            if sim.t<=target+2.0: break
    snap(j)
    if j%10==0:
        print(j,ty,k,sim.N,round(time.time()-t0),flush=True); np.savez(f'E_{which}.npz',E=E,ts=ts,done=j)
s.to_parquet(f'S_{which}.parquet'); np.savez(f'E_{which}.npz',E=E,ts=ts,done=len(ts))
print('done',time.time()-t0)
