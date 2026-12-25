# independent backward integration: JPL covariance clones, 8 planets + Ceres/Vesta/Pallas, random Yarkovsky drift
import sys,json,requests,re,numpy as np,rebound
A,B,DA,DB,TMAX,out=sys.argv[1],sys.argv[2],float(sys.argv[3]),float(sys.argv[4]),float(sys.argv[5]),sys.argv[6]
N=int(sys.argv[7]); rng=np.random.default_rng(int(sys.argv[8])); k=0.01720209895; T0=2461200.5; D=np.pi/180
def hz(body,jd):
    import time
    for _k in range(5):
     try:
      t=requests.get('https://ssd.jpl.nasa.gov/api/horizons.api',params=dict(format='text',COMMAND=f"'{body}'",EPHEM_TYPE='VECTORS',CENTER="'500@10'",TLIST=f"'{jd}'",OUT_UNITS='AU-D',VEC_TABLE='2',REF_PLANE='ECLIPTIC',CSV_FORMAT='YES'),timeout=40).text; t.split('$$SOE')[1]; break
     except (requests.RequestException,IndexError): time.sleep(2+2*_k)
    r=t.split('$$SOE')[1].split('$$EOE')[0].split(','); return [float(x) for x in r[2:8]]
M=dict(zip(['1','2','3','4','5','6','7','8','1;','4;','2;'],[1/6023600,1/408523.71,1/328900.56,1/3098708,1/1047.3486,1/3497.898,1/22902.98,1/19412.24,4.72e-10,1.30e-10,1.03e-10]))
def base(jd):
    s=rebound.Simulation(); s.G=k*k; s.add(m=1.)
    for b,m in M.items():
        x=hz(b,jd); s.add(m=m,x=x[0],y=x[1],z=x[2],vx=x[3],vy=x[4],vz=x[5])
    s.N_active=len(M)+1; return s
def clones(name):
    j=requests.get('https://ssd-api.jpl.nasa.gov/sbdb.api',params={'sstr':name,'cov':'mat','full-prec':1},timeout=40).json()
    c=j['orbit']['covariance']; el={e['name']:float(e['value']) for e in c['elements']}; lab=c['labels'][:6]
    C=np.array(c['data'],float)[:6,:6]; ep=float(c['epoch'])
    nm={'node':'om','peri':'w'}; mu=np.array([el[nm.get(l,l)] if nm.get(l,l) in el else el[l] for l in lab])
    S=rng.multivariate_normal(np.zeros(6),C,N,method='eigh'); S[0]=0; X=mu+S
    s=base(ep); na=s.N
    for r in X:
        d=dict(zip([nm.get(l,l) for l in lab],r)); a=d['q']/(1-d['e'])
        s.add(primary=s.particles[0],a=a,e=d['e'],inc=d['i']*D,Omega=d['om']*D,omega=d['w']*D,M=k/a**1.5*(ep-d['tp']))
    s.move_to_com(); s.integrator='ias15'; s.integrate(T0-ep)
    p0=s.particles[0]; return [[p.x-p0.x,p.y-p0.y,p.z-p0.z,p.vx-p0.vx,p.vy-p0.vy,p.vz-p0.vz] for p in list(s.particles)[na:]]
ca,cb=clones(A),clones(B); s=base(T0); na=s.N
def el(x):
    q=rebound.Simulation(); q.G=k*k; q.add(m=1.); q.add(x=x[0],y=x[1],z=x[2],vx=x[3],vy=x[4],vz=x[5]); o=q.particles[1].orbit(primary=q.particles[0]); return np.array([o.a,o.e,o.inc,o.Omega,o.omega,o.M])
ea,eb=el(ca[0]),el(cb[0]); off=eb-ea; off=np.where(abs(off)>3,off-np.sign(off)*2*np.pi,off)
nb=[]
for _ in range(N):
    g=ea+off*rng.normal(size=6)
    q=rebound.Simulation(); q.G=k*k; q.add(m=1.); q.add(primary=q.particles[0],a=g[0],e=g[1],inc=g[2],Omega=g[3],omega=g[4],M=g[5]); p=q.particles[1]; nb.append([p.x,p.y,p.z,p.vx,p.vy,p.vz])
ca=[ca[0]]*N; cb=nb
for x in ca+cb: s.add(x=x[0],y=x[1],z=x[2],vx=x[3],vy=x[4],vz=x[5])
s.move_to_com(); s.integrator='whfast'; s.dt=-4.
# max drift ~ 4e-4 au/Myr at 1 km, cos(obliquity) uniform, zero for nominal clones
dr=np.r_[rng.uniform(-1,1,N)*4e-4/DA,rng.uniform(-1,1,N)*4e-4/DB]; dr[:N]=0
step=10.; T=[];R=[]
def orb():
    o=[p.orbit(primary=s.particles[0]) for p in list(s.particles)[na:]]
    return np.array([[q.a,q.e,q.inc,q.Omega,q.omega,q.M] for q in o])
W=lambda x:(x+np.pi)%(2*np.pi)-np.pi
for n in range(int(TMAX/step)+1):
    if n: s.integrate(-n*step*365.25,exact_finish_time=0)
    E=orb(); a1,b1=E[:N,None,:],E[None,N:,:]; d=b1-a1
    lam=W(d[...,3])+W(d[...,4])+W(d[...,5]); T.append(-s.t/365.25)
    am,em,im=E[:,0].mean(),E[:,1].mean(),E[:,2].mean(); v=29784.7/np.sqrt(am)
    dv=v*np.sqrt(1.25*(d[...,0]/am)**2+2*d[...,1]**2+2*(np.sin(b1[...,2])-np.sin(a1[...,2]))**2+1e-5*np.degrees(W(d[...,3]))**2*0+0.5*(np.sin(im)*W(d[...,3]))**2+0.5*(em*(W(d[...,3])+W(d[...,4])))**2)
    R.append([lam/D,dv,W(d[...,3])/D,W(d[...,3]+d[...,4])/D])
    # kick for drift: going back in time a changes by -da/dt*step
    for i in range(2*N):
        p=s.particles[na+i]; a=E[i,0]; da=-dr[i]*1e-6*step; p0=s.particles[0]
        vx,vy,vz=p.vx-p0.vx,p.vy-p0.vy,p.vz-p0.vz; f=k*k*da/(2*a*a*(vx*vx+vy*vy+vz*vz)); p.vx+=f*vx;p.vy+=f*vy;p.vz+=f*vz
T=np.array(T);R=np.array(R); np.savez(out,T=T,R=R)
lam,dv=R[:,0,0],R[:,1,0]
c=0;hits=[]
for j in range(N):
    q=lam[:,j]; z=np.where(np.sign(q[1:])!=np.sign(q[:-1]))[0]
    if len(z): c+=1; hits.append(dv[z,j].min())
hits=np.array(hits); print(A,'NULL',N,'fakes; cross within',TMAX,':',c,'; with dv at crossing <0.05/<0.1/<0.2 m/s:',[(hits<x).sum() for x in (.05,.1,.2)],' median dv at crossing',np.median(hits).round(3))
