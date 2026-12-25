import sys,json,time,os,fcntl,requests
import numpy as np
from common import *
from cls2 import classify2
EP0=2461200.5
def cov(des):
    f=D+'dl/cov_'+des.replace(' ','')+'.json'
    if not os.path.exists(f):
        lk=open(W+'/shared/horizons.lock','w');fcntl.flock(lk,fcntl.LOCK_EX)
        for k in range(8):
            r=requests.get('https://ssd-api.jpl.nasa.gov/sbdb.api',params=dict(sstr=des,cov='mat',**{'full-prec':'true'}),timeout=40)
            if r.status_code==200 and 'orbit' in r.json(): open(f,'w').write(r.text);break
            print(des,r.status_code,r.text[:150]);time.sleep(4+4*k)
        time.sleep(.5)
    j=json.load(open(f))['orbit'];c=j.get('covariance')
    if not c: return None
    C=np.array(c['data'],float);lab=c['labels'];el={e['name']:float(e['value']) for e in (c.get('elements') or j['elements']) if e['value'] is not None}
    return j,C,lab,el,float(c.get('epoch') or j['epoch'])
def clones(des,N,seed=1):
    r=cov(des)
    if r is None: return None
    j,C,lab,el,ep=r;mu=np.array([el['e'],el['q'],el['tp'],el['om'],el['w'],el['i']])
    C6=C[:6,:6];s=np.sqrt(np.diag(C6));K=C6/np.outer(s,s);w,V=np.linalg.eigh(K);w=np.clip(w,0,None)
    z=np.random.default_rng(seed).normal(size=(N,6));z[0]=0
    X=mu+(z*np.sqrt(w))@V.T*s;e,q,tp,om,om2,inc=X.T;ok=(e<1)&(e>0)&(q>0);X=X[ok];e,q,tp,om,om2,inc=X.T
    a=q/(1-e);r_=np.radians
    M=np.sqrt(GMS/a**3)*(ep-tp)
    return el2xv(a,e,r_(inc),r_(om),r_(om2),M),ep,a,lab,s
def go(des,pl,T,N,tag='real',seed=1,xs=None):
    r=clones(des,N,seed)
    if r is None: print(des,'no covariance');return
    print(des,'cov ok',flush=True)
    x,ep,a,lab,sg=r
    P=json.load(open(D+f'planets_{EP0}.json'));names=['sun','mer','ven','ear','moo','mar','jup','sat','ura','nep']
    def pl_sim():
        s=rebound.Simulation();s.integrator='ias15'
        for n in names: s.add(m=GM[n],x=P[n][0],y=P[n][1],z=P[n][2],vx=P[n][3],vy=P[n][4],vz=P[n][5])
        s.integrate(ep-EP0,exact_finish_time=1);return s
    outs=[]
    for sgn in(1,-1):
        s=pl_sim();t0=s.t;S=s.particles[0]
        for q in x: s.add(m=0,x=q[0]+S.x,y=q[1]+S.y,z=q[2]+S.z,vx=q[3]+S.vx,vy=q[4]+S.vy,vz=q[5]+S.vz)
        s.N_active=len(names);s.testparticle_type=0;s.dt=sgn*.5
        st=180.;nt=int(T*365.25/st);o=np.empty((nt+1,len(x)));buf=np.empty((s.N,3));bv=buf.copy();md=np.full(len(x),9.)
        for k in range(nt+1):
            s.integrate(t0+sgn*k*st);s.serialize_particle_data(xyz=buf,vxvyvz=bv)
            X=np.hstack([buf,bv]);X=X-X[0]
            me,mm=GM['ear'],GM['moo'];X[3]=(me*X[3]+mm*X[4])/(me+mm)
            l,_,_=lam_a(X[1:]);ip={'V':2,'E':3,'M':5}[pl];o[k]=(l[9:]-l[ip-1])%360
        outs.append(o)
    d=np.vstack([outs[1][::-1],outs[0][1:]]);yr=(np.arange(len(d))-(len(outs[1])-1))*180/365.25+(ep-EP0)/365.25
    R=[classify2(d[:,j],yr) for j in range(d.shape[1])]
    from collections import Counter
    co=[r for r in R if r['type']!='circ'];q=lambda v:np.round(np.percentile(v,[5,50,95]),0).tolist() if len(v) else None
    out=dict(des=des,tag=tag,N=len(R),sig_a=float(np.std(a)),frac=len(co)/len(R),types=dict(Counter(r['type'] for r in R)),nom=R[0],t0=q([r['t0'] for r in co]),t1=q([r['t1'] for r in co]),ncyc=q([r['ncyc'] for r in co]))
    print(json.dumps(out),flush=True);open(D+'clones.jsonl','a').write(json.dumps(out)+'\n')
    np.savez_compressed(D+f'cl_{des.replace(" ","")}.npz',d=d[::2].astype(np.float32),yr=yr[::2])
if __name__=='__main__':
    pl,T,N=sys.argv[1],float(sys.argv[2]),int(sys.argv[3])
    for des in sys.argv[4].split(','):
        t=time.time()
        try: go(des,pl,T,N)
        except Exception as e: print(des,'ERR',repr(e)[:300],flush=True)
        print(des,round(time.time()-t),'s',flush=True)
