import json,sys,os,urllib.parse,urllib.request,numpy as np,rebound,time
W=os.path.dirname(os.path.abspath(__file__)); AU=149597870.700
GM=dict(sun=132712440041.93938,mer=22031.86855,ven=324858.592,ear=398600.435436,moo=4902.800066,mar=42828.375214,jup=126712764.1,sat=37940584.8418,ura=5794556.4,nep=6836527.10058)
ID=dict(mer=199,ven=299,ear=399,moo=301,mar=499,jup=5,sat=6,ura=7,nep=8)
def hz(cmd,jd,jd2=None,step=None,center='500@10'):
    p=dict(format='json',COMMAND="'%s'"%cmd,OBJ_DATA="'NO'",MAKE_EPHEM="'YES'",EPHEM_TYPE="'VECTORS'",CENTER="'%s'"%center,REF_PLANE="'ECLIPTIC'",OUT_UNITS="'AU-D'",VEC_TABLE="'2'",CSV_FORMAT="'YES'")
    if jd2 is None: p['TLIST']="'%.6f'"%jd; p['TLIST_TYPE']="'JD'"
    else: p.update(START_TIME="'JD%.1f'"%jd,STOP_TIME="'JD%.1f'"%jd2,STEP_SIZE="'%s'"%step)
    for k in range(5):
        try:
            r=json.load(urllib.request.urlopen('https://ssd.jpl.nasa.gov/api/horizons.api?'+urllib.parse.urlencode(p),timeout=60))['result']; break
        except Exception as e: time.sleep(3); r=str(e)
    if '$$SOE' not in r: raise RuntimeError(r[-600:])
    return np.array([[float(x) for x in [l.split(',')[0]]+l.split(',')[2:8]] for l in r.split('$$SOE')[1].split('$$EOE')[0].strip().splitlines()])
K=0.01720209895; GMS=GM['sun']/AU**3*86400**2
def el2xv(q,e,inc,om,w,tp,t):
    a=q/(1-e);M=np.sqrt(GMS/a**3)*(t-tp);M=(M+np.pi)%(2*np.pi)-np.pi;E=M+e*np.sin(M)
    for _ in range(60):E-= (E-e*np.sin(E)-M)/(1-e*np.cos(E))
    r=a*(1-e*np.cos(E));x=a*(np.cos(E)-e);y=a*np.sqrt(1-e*e)*np.sin(E);n=np.sqrt(GMS*a)/r;vx=-n*np.sin(E);vy=n*np.sqrt(1-e*e)*np.cos(E)
    co,so,cw,sw,ci,si=np.cos(om),np.sin(om),np.cos(w),np.sin(w),np.cos(inc),np.sin(inc)
    P=np.array([co*cw-so*sw*ci,so*cw+co*sw*ci,sw*si]);Q=np.array([-co*sw-so*cw*ci,-so*sw+co*cw*ci,cw*si])
    return np.r_[P*x+Q*y,P*vx+Q*vy]
def clones(f,n,seed=11,infl=1):
    d=json.load(open(f))['orbit'];c=d['covariance'];el=c.get('elements') or d['elements'];v={x['name']:float(x['value']) for x in el}
    m=np.array([v[k] for k in('e','q','tp','om','w','i')]);C=np.array(c['data'],float)*infl**2
    X=np.vstack([m,np.random.default_rng(seed).multivariate_normal(m,C,n,method='eigh')]);t=float(c['epoch']);D=np.pi/180
    return t,np.array([el2xv(x[1],x[0],x[5]*D,x[3]*D,x[4]*D,x[2],t) for x in X])
def planets(t,nomars=False,cache={}):
    out={k:hz(i,t)[0,1:] for k,i in ID.items()};return out
def build(pl,xv,massless=()):
    s=rebound.Simulation();s.G=1.;f=1/AU**3*86400**2
    s.add(m=GM['sun']*f)
    for k,z in pl.items(): s.add(m=0. if k in massless else GM[k]*f,x=z[0],y=z[1],z=z[2],vx=z[3],vy=z[4],vz=z[5])
    s.N_active=1+len(pl)
    for z in xv: s.add(x=z[0],y=z[1],z=z[2],vx=z[3],vy=z[4],vz=z[5])
    s.move_to_com();return s
