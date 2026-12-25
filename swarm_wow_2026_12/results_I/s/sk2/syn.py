from sim import *
def dsh(x,y):
    q1,e1,i1,O1,w1=x;q2,e2,i2,O2,w2=y;dO=(O2-O1+np.pi)%(2*np.pi)-np.pi;S=4*np.sin((i2-i1)/2)**2+np.sin(i1)*np.sin(i2)*4*np.sin(dO/2)**2
    I=2*np.arcsin(np.sqrt(np.clip(S/4,0,1)));P=w2-w1+2*np.arcsin(np.clip(np.cos((i2+i1)/2)*np.sin(dO/2)/np.cos(I/2),-1,1));return np.sqrt((e2-e1)**2+(q2-q1)**2+S+((e1+e2)*np.sin(P/2))**2)
def nomstate(f):
    t,x=clones(f,0,1);S=build(planets(t),x);S.integrator='ias15';S.integrate(2461200.5-t);return S.particles[S.N_active].orbit(primary=S.particles[0])
o=nomstate('201520DA54.json');c=nomstate('P202420OC2.json');el=lambda o:np.array([o.a*(1-o.e),o.e,o.inc,o.Omega,o.omega]);b=el(o);D0=dsh(b,el(c));print('real D now',D0,'da',c.a-o.a)
rng=np.random.default_rng(5);X=[b,el(c)];Ms=[o.M,c.M]
while len(X)<302:
    # random direction: e,q,i, node, and longitude of perihelion each contribute at the D scale
    v=rng.normal(size=5);step=lambda s:np.array([b[0]+s*v[0],b[1]+s*v[1],b[2]+s*v[2],b[3]+s*v[3]/np.sin(b[2]),b[4]-s*v[3]/np.sin(b[2])+s*v[4]/b[1]])
    lo,hi=0,.2
    for _ in range(40):
        m=(lo+hi)/2
        if dsh(b,step(m))<D0: lo=m
        else: hi=m
    y=step(lo);a=y[0]/(1-y[1])
    if 2.45<a<2.8 and y[2]>0.01: X.append(y);Ms.append(rng.uniform(0,2*np.pi))
X=np.array(X);jd=2461200.5;pl=planets(jd);me,mm=GM['ear'],GM['moo'];pl['ear']=(me*pl['ear']+mm*pl['moo'])/(me+mm);GM['ear']=me+mm;del pl['moo']
xv=[]
for x,M in zip(X,Ms): a=x[0]/(1-x[1]);xv.append(el2xv(x[0],x[1],x[2],x[3],x[4],-((M+np.pi)%(2*np.pi)-np.pi)/np.sqrt(GMS/a**3),0.))
S=build(pl,xv);S.integrator='ias15';na=S.N_active;T=np.arange(0,2001,40.);R=[]
for j,t in enumerate(T):
    S.integrate(-t*365.25);E=np.array([el(S.particles[na+k].orbit(primary=S.particles[0])) for k in range(len(X))]);R.append(dsh(E[0],E.T))
    if j%5==0:
        r=np.array(R)[:,1:];m=r.min(0);print(int(t),'real min %.4f max %.4f'%(m[0],r[:,0].max()),'| synthetic: frac min D<=real %.3f, min<.02 %.3f, median now %.3f, frac max<=real max %.3f, frac max<=.055 %.3f'%((m[1:]<=m[0]).mean(),(m[1:]<.02).mean(),np.median(r[-1,1:]),(r[:,1:].max(0)<=r[:,0].max()).mean(),(r[:,1:].max(0)<.055).mean()),flush=True);np.save('syn.npy',np.array(R))
