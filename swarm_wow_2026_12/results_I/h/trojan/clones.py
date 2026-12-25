"""clones.py NAME PLANETTAG(res or 1:1) NCL TKYR DT  -> saves cl_<pdes>.npy (back+fwd), clone 0 = nominal"""
import sys,requests,json,os,time,numpy as np
from integ import *
def cov(name):
    f='dl/cov_'+name.replace(' ','_').replace('/','-')+'.json'
    if not os.path.exists(f):
        for t in range(5):
            r=requests.get('https://ssd-api.jpl.nasa.gov/sbdb.api',params={'sstr':name,'cov':'mat','full-prec':'true'},timeout=40)
            if r.ok and 'orbit' in r.json(): open(f,'w').write(r.text); break
            time.sleep(4)
    return json.load(open(f))
def clones(name,N,seed=1):
    j=cov(name); c=j['orbit'].get('covariance')
    if not c: raise SystemExit(name+': no covariance')
    el={x['name']:float(x['value']) for x in (c.get('elements') or j['orbit']['elements'])}; lab=c['labels']; C=np.array(c['data'],float)
    nm={'e':'e','q':'q','tp':'tp','node':'om','peri':'w','i':'i'}
    m=np.array([el[nm[l]] if l in nm else 0. for l in lab]); ep=float(c['epoch'] if c.get('elements') else j['orbit']['epoch'])
    rng=np.random.default_rng(seed); s=np.sqrt(np.diag(C)); s[s==0]=1e-300; R=C/np.outer(s,s)
    w,V=np.linalg.eigh((R+R.T)/2); Z=rng.standard_normal((N-1,len(m)))*np.sqrt(np.clip(w,0,None)); D_=(Z@V.T)*s
    E=np.vstack([m,m+D_]); L={nm.get(l,l):k for k,l in enumerate(lab)}
    S=[];ok=[]
    for x in E:
        e,q,tp=x[L['e']],x[L['q']],x[L['tp']]
        if not 0<e<1 or q<=0: S.append(None); continue
        a=q/(1-e); M=np.degrees(np.sqrt(K/a**3)*(ep-tp)); S.append(el2st(a,e,x[L['i']],x[L['om']],x[L['w']],M))
    return ep,[s for s in S if s is not None],sum(s is None for s in S)
def go(name,N,T,dt,seed=1):
    ep,S,bad=clones(name,N,seed); out=[]
    for sg in (-1,1):
        sim,sun=base(ep); o,w=run([s+sun for s in S],sim,sg*T,int(T/dt),dt=float(os.environ['DT']) if os.environ.get('DT') else None); out.append(o)
    X=np.concatenate([out[0][::-1],out[1][1:]]); np.save('cl_'+name.replace(' ','_').replace('/','-')+'.npy',X.astype('f8')); print(name,'epoch',ep,'clones',len(S),'unbound',bad,'wall',w,flush=True)
if __name__=='__main__':
    N,T,dt=int(sys.argv[1]),float(sys.argv[2]),float(sys.argv[3])
    for n in sys.argv[4:]:
        try: go(n,N,T,dt)
        except BaseException as ex: print(n,'FAILED',repr(ex),flush=True)
