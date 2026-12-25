# barycentric Kepler fit to MPC astrometry (own fit, X05/ground), LM, covariance clones
import json,sys,numpy as np
from astropy.time import Time
from astropy.coordinates import get_body_barycentric,EarthLocation,solar_system_ephemeris
import astropy.units as u
from scipy.optimize import least_squares
from bary import *
from functools import lru_cache
import requests
PC={'X05':(289.25058,.864981,-.500958),'W84':(289.19360,.864980,-.500960)}
def obspos(jd_utc,code):
    t=Time(jd_utc,format='jd',scale='utc')
    lon,rc,rs=PC.get(code,PC['X05'])
    E=get_body_barycentric('earth',t).xyz.to_value(u.au).T
    loc=EarthLocation.from_geocentric(*(6378.137*np.array([rc*np.cos(np.radians(lon)),rc*np.sin(np.radians(lon)),rs])*u.km))
    g=loc.get_gcrs_posvel(t)[0].xyz.to_value(u.au).T
    return E+g,t.tdb.jd
R_ec=np.array([[1,0,0],[0,np.cos(eps),np.sin(eps)],[0,-np.sin(eps),np.cos(eps)]])  # eq->ecl
def prop(s,dt):  # s (6,) barycentric ecliptic; dt array
    a,e,q,i,om,w,r=rv2el(s[:3,None],s[3:,None]);a,e,q=a[0],e[0],q[0]
    if e>=1 or a<0: # straight universal via f,g series fallback
        r0=s[:3];v0=s[3:];R0=np.linalg.norm(r0);uu=GMall/R0**3;rv=(r0@v0)/R0**2
        f=1-uu*dt**2/2+uu*rv*dt**3/2;g=dt-uu*dt**3/6
        return np.outer(r0,f)+np.outer(v0,g)
    c=(1-r[0]/a)/e;sg=(s[:3]@s[3:])/np.sqrt(GMall*a)/e;E=np.arctan2(sg,c);M=E-e*np.sin(E)
    n=np.sqrt(GMall/a**3)
    dt=np.atleast_1d(dt);o1=np.ones(len(dt));return el2rv(q*o1,e*o1,*(np.radians([i[0],om[0],w[0]])[:,None]*o1),dt+(M/n)[0]*1 if np.ndim(M) else dt+M/n,GM=GMall)[0]
def predict(s,ep,O,tdb):
    lt=np.zeros(len(tdb))
    for _ in range(3):
        X=(R_ec.T@prop(s,tdb-ep-lt)).T-O;D=np.linalg.norm(X,axis=1);lt=D/173.1446327
    return np.degrees(np.arctan2(X[:,1],X[:,0]))%360,np.degrees(np.arcsin(X[:,2]/D)),D
def load(des):
    j=json.load(open('obs/'+des.replace(' ','')+'.json'))
    rows=[]
    for o in j:
        if o.get('ra') is None: continue
        t=Time(o['obstime'].rstrip('Z')).jd
        f=lambda k,d:float(o[k]) if o.get(k) not in (None,'') else d
        rows.append((t,float(o['ra']),float(o['dec']),max(f('rmsra',.1),.03),max(f('rmsdec',.1),.03),o['stn']))
    return rows
def fit(rows,verbose=1,extra=None):
    t=np.array([r[0] for r in rows]);ra=np.array([r[1] for r in rows]);de=np.array([r[2] for r in rows]);sr=np.array([r[3] for r in rows]);sd=np.array([r[4] for r in rows])
    O=np.zeros((len(t),3));tdb=np.zeros(len(t))
    for c in set(r[5] for r in rows):
        k=np.array([r[5]==c for r in rows]);O[k],tdb[k]=obspos(t[k],c)
    ep=tdb[len(tdb)//2];best=None
    def res(s):
        a,d,_=predict(s*SC,ep,O,tdb);return np.r_[((a-ra+180)%360-180)*np.cos(np.radians(de))*3600/sr,(d-de)*3600/sd]
    SC=np.array([1,1,1,1e-3,1e-3,1e-3])
    k=len(t)//2;u0=np.array([np.cos(np.radians(ra[k]))*np.cos(np.radians(de[k])),np.sin(np.radians(ra[k]))*np.cos(np.radians(de[k])),np.sin(np.radians(de[k]))])
    for D in (35,45,55,70):
        x=R_ec@(O[k]+D*u0);h=np.cross([0,0,1],x);v=h/np.linalg.norm(h)*np.sqrt(GMall/np.linalg.norm(x))
        try: s=least_squares(res,np.r_[x,v]/SC,x_scale='jac',method='trf',max_nfev=200)
        except Exception as ex: print(repr(ex)); continue
        if best is None or s.cost<best.cost: best=s
    J=best.jac;C=np.linalg.inv(J.T@J)
    chi=2*best.cost;dof=2*len(t)-6
    return dict(s=best.x*SC,C=C*np.outer(SC,SC),chi2=chi,dof=dof,ep=ep,res=res(best.x),t=t)
def cl(f,n,seed=1,infl=True):
    k=max(1,f['chi2']/f['dof']) if infl else 1
    L=np.random.default_rng(seed).multivariate_normal(f['s'],f['C']*k,size=n,method='eigh');return np.vstack([f['s'],L])
if __name__=='__main__':
    for des in sys.argv[1:]:
        rows=load(des);f=fit(rows);X=cl(f,4000)
        a,e,q,i,om,w,r=rv2el(X[:,:3].T,X[:,3:].T);b=e<1
        p=lambda z:'%.2f [%.2f %.2f]'%(z[0],*np.percentile(z[1:],[2.5,97.5]))
        print(des,'n',len(rows),'chi2/dof %.1f/%d'%(f['chi2'],f['dof']),'bound',round(b.mean(),3),'1/a',p(1/a*1000),'e-3 | q',p(q),'i',p(i),'r',p(r),'a(med,68)',np.round(np.percentile(a[b],[16,50,84]),0))
