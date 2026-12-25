# many objects, 50 clones each, MERCURIUS dt=4d, EMB; usage: T N out des,des,... [nomars]
import sys,json
from clones import *
from collections import Counter
T,N,tag,L=float(sys.argv[1]),int(sys.argv[2]),sys.argv[3],sys.argv[4].split(',');nom=len(sys.argv)>5
P=json.load(open(D+f'planets_{EP0}.json'));names=['sun','mer','ven','emb','mar','jup','sat','ura','nep'];gm=dict(GM)
if nom: gm['mar']=0.
XS=[];own=[]
for d in L:
    try: r=clones(d,N)
    except Exception as e: print(d,'ERR',e);continue
    if r is None: print(d,'no cov');continue
    x,ep=r[0],r[1]
    if ep!=EP0:
        s=rebound.Simulation();s.integrator='ias15'
        for n in names: s.add(m=GM[n],**dict(zip(['x','y','z','vx','vy','vz'],P[n])))
        s.integrate(ep-EP0);S=s.particles[0]
        for y in x: s.add(m=0,x=y[0]+S.x,y=y[1]+S.y,z=y[2]+S.z,vx=y[3]+S.vx,vy=y[4]+S.vy,vz=y[5]+S.vz)
        s.N_active=9;s.integrate(0);S=s.particles[0]
        x=np.array([[p.x-S.x,p.y-S.y,p.z-S.z,p.vx-S.vx,p.vy-S.vy,p.vz-S.vz] for p in s.particles[9:]])
    XS.append(x);own+=[d]*len(x)
x=np.vstack(XS);own=np.array(own);print(len(x),'clones',flush=True)
def run(g):
    s=rebound.Simulation();s.integrator='mercurius';s.dt=g*4.;S=np.array(P['sun'])
    for n in names: s.add(m=gm[n],**dict(zip(['x','y','z','vx','vy','vz'],P[n])))
    for q in x+S: s.add(m=0,**dict(zip(['x','y','z','vx','vy','vz'],q)))
    s.N_active=9;s.testparticle_type=0;s.move_to_com();st=2000.;nt=int(T*365.25/st);o=np.empty((nt+1,len(x)),np.float32);b=np.empty((s.N,3));v=b.copy()
    for k in range(nt+1):
        s.integrate(g*k*st);s.serialize_particle_data(xyz=b,vxvyvz=v);X=np.hstack([b,v]);X=X-X[0];l,_,_=lam_a(X[1:]);o[k]=(l[8:]-l[3])%360
    return o
f=run(1);b=run(-1);d=np.vstack([b[::-1],f[1:]]);yr=(np.arange(len(d))-len(b)+1)*2000/365.25
np.savez_compressed(D+f'mcl_{tag}.npz',d=d,yr=yr,own=own);p=lambda v:np.round(np.percentile(v,[5,50,95])).tolist() if len(v) else None
for n in dict.fromkeys(own):
    R=[classify2(d[:,j],yr,sm=20.) for j in np.where(own==n)[0]];co=[r for r in R if r['type']!='circ']
    o=dict(des=n,tag=tag,N=len(R),frac=len(co)/len(R),types=dict(Counter(r['type'] for r in R)),nom=R[0],t0=p([r['t0'] for r in co]),t1=p([r['t1'] for r in co]),lo=p([r['lo'] for r in co]),hi=p([r['hi'] for r in co]))
    print(json.dumps(o),flush=True);open(D+'mclones.jsonl','a').write(json.dumps(o)+'\n')
