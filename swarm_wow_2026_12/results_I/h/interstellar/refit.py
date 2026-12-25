# independent least-squares refit of MPC astrometry; own force model; gravity-only and with A1/A2
from lib import *
import sys,re,subprocess
from astropy.time import Time
from astropy.coordinates import get_body_barycentric, EarthLocation
import astropy.units as u
from astropy.utils import iers; iers.conf.auto_download=False; iers.conf.iers_degraded_accuracy='warn'
import warnings; warnings.filterwarnings('ignore')
def obs(des):
    f='dl/mpc/'+re.sub(r'\W','_',des)+'.json'
    if not os.path.exists(f):
        r=subprocess.run(['curl','-s','-m','60','-X','GET','https://data.minorplanetcenter.net/api/get-obs','-H','Content-Type: application/json','-d',json.dumps({'desigs':[des],'output_format':['OBS80']})],capture_output=True,text=True).stdout
        json.loads(r)[0]['OBS80']; open(f,'w').write(r)
    return json.load(open(f))[0]['OBS80'].splitlines()
OC={}
for l in open('dl/mpc/ObsCodes.html'):
    m=re.match(r'(\w\d\d) ([ \d.]{9}) ?([ \d.]{8}) ?([ +\-\d.]{9})',l)
    if m:
        try: OC[m[1]]=(float(l[4:13]),float(l[13:21]),float(l[21:30]))
        except: pass
eps=np.radians(84381.448/3600); RE=np.array([[1,0,0],[0,np.cos(eps),np.sin(eps)],[0,-np.sin(eps),np.cos(eps)]])
AU=149597870.7
def parse(des):
    L=obs(des); out=[]; i=0
    while i<len(L):
        l=L[i]; code=l[77:80]; k=l[14]
        if k=='X': i+=1; continue
        try:
            y,m,d=int(l[15:19]),int(l[20:22]),float(l[23:32]); ra=(int(l[32:34])+int(l[35:37])/60+float(l[38:44])/3600)*15
            sg=-1 if l[44]=='-' else 1; de=sg*(int(l[45:47])+int(l[48:50])/60+float(l[51:56] or 0)/3600)
        except ValueError: i+=1; continue
        t=Time(dict(year=y,month=m,day=int(d)),format='ymdhms',scale='utc'); jd=t.jd+(d-int(d)); g=None
        if k in 'Ss' or (i+1<len(L) and L[i+1][14]=='s'):
            n=L[i+1]; un=n[32]; g=[]
            for a in (34,46,58):
                s=n[a:a+12].replace(' ',''); 
                try:g.append(float(s))
                except: g=None;break
            if g is not None: g=np.array(g)/(AU if un=='1' else 1)
            i+=2
            if g is None: continue
        else:
            i+=1
            if code not in OC: continue
        out.append((jd,ra,de,code,g,y))
    jd=np.array([o[0] for o in out]); T=Time(jd,format='jd',scale='utc'); 
    E=get_body_barycentric('earth',T).xyz.to(u.au).value.T
    gst=T.sidereal_time('mean','greenwich').rad
    for n,o in enumerate(out):
        if o[4] is not None: E[n]+=o[4]
        else:
            lo,rc,rs=OC[o[3]]; th=gst[n]+np.radians(lo); E[n]+=np.array([rc*np.cos(th),rc*np.sin(th),rs])*6378.137/AU
    # precession of site vector neglected: < 0.4 deg of 1 Earth radius since 1970s (<0.02 arcsec at 1 au)
    # shift to our barycentre: use Sun-relative positions
    S=get_body_barycentric('sun',T).xyz.to(u.au).value.T
    return dict(tdb=T.tdb.jd,ra=np.radians([o[1] for o in out]),de=np.radians([o[2] for o in out]),E=(E-S)@RE.T,code=np.array([o[3] for o in out]))
def model(p,ep,o,ngt,rt=None):
    el=p[:6]; ng=ngt(p[6:]); y0=state(el,ep)+sun(ep); n=len(o['tdb']); P=np.empty((n,3)); 
    ordr=np.argsort(o['tdb']); a=[k for k in ordr if o['tdb'][k]>=ep]; b=[k for k in ordr[::-1] if o['tdb'][k]<ep]
    for seq in (a,b):
        y=y0.copy(); t=ep
        for k in seq:
            y,_=goy(y,t,ng,rt,dir=1 if o['tdb'][k]>=t else -1,tol=1e-11,tstop=o['tdb'][k]) if o['tdb'][k]!=t else (y,t); t=o['tdb'][k]
            s=sun(t); ob=s[:3]+o['E'][k]
            x=y[:3]; tau=0
            for _ in range(3):
                tau=np.linalg.norm(x-ob)/173.144632674; ac=-GMT*y[:3]/np.linalg.norm(y[:3])**3; x=y[:3]-tau*y[3:]+.5*tau*tau*ac
            P[k]=(x-ob)@RE
    ra=np.arctan2(P[:,1],P[:,0]); de=np.arcsin(P[:,2]/np.linalg.norm(P,axis=1))
    return np.r_[((o['ra']-ra+np.pi)%(2*np.pi)-np.pi)*np.cos(o['de']),o['de']-de]*206264.806
def fit(d,o,mode,sig=None,verbose=False,p0=None,mask=None,iters=12):
    G=[G0,4.6142,2.15,5.093,2.808,0.]; CO=[1.,0.,2.,0.,1.,0.]
    nn={'grav':0,'A1A2':2,'A1':1,'COA1A2':2}[mode]; b=CO if mode[:2]=='CO' else G
    ngt=lambda v:np.r_[np.r_[v,np.zeros(3-len(v))],b]
    p=np.r_[d['el'],np.zeros(nn)] if p0 is None else np.array(p0); n=len(o['tdb']); m=np.ones(n,bool) if mask is None else mask.copy()
    st=np.r_[[1e-7,1e-7,1e-5,1e-6,1e-6,1e-6],[1e-10]*nn]; w0=1/(sig if sig is not None else np.ones(n))
    for it in range(iters):
        r=model(p,d['ep'],o,ngt); J=np.empty((2*n,len(p)))
        for j in range(len(p)):
            q=p.copy();q[j]+=st[j];s=p.copy();s[j]-=st[j]; J[:,j]=(model(s,d['ep'],o,ngt)-model(q,d['ep'],o,ngt))/(2*st[j])
        z=np.hypot(r[:n],r[n:])*w0; 
        if it>0:
            sc=np.sqrt((z[m]**2).sum()/(2*m.sum()-len(p))); m2=z<max(3.5*sc*1.2,1.0) ; same=(m2==m).all(); m=m2
        else: same=False
        W=np.r_[w0*m,w0*m]; A=J*W[:,None]; cs=np.linalg.norm(A,axis=0)+1e-300; dx,*_=np.linalg.lstsq(A/cs,r*W,rcond=1e-14); dx/=cs; p=p+dx
        if same and (np.abs(dx)/(1/np.sqrt(np.diag(np.linalg.pinv(A.T@A/np.outer(cs,cs))))**-1/cs)<.02).all(): break
    r=model(p,d['ep'],o,ngt); W=np.r_[w0*m,w0*m]; dof=2*m.sum()-len(p); chi2=((r*W)**2).sum()
    N=(J*W[:,None]); cs=np.linalg.norm(N,axis=0); C=np.linalg.inv((N/cs).T@(N/cs))/np.outer(cs,cs)
    return dict(p=p,C=C*max(chi2/dof,1),chi2=chi2,dof=dof,m=m,r=r,ngt=ngt,rms=np.sqrt((r[np.r_[m,m]]**2).mean()))
def orig(d,F,n=60,seed=2):
    rng=np.random.default_rng(seed); f=lambda p:invA(go(p[:6],d['ep'],F['ngt'](p[6:]))[0])*1e6
    s=np.sqrt(np.diag(F['C'])); R=F['C']/np.outer(s,s); w,V=np.linalg.eigh((R+R.T)/2); M=V*np.sqrt(np.clip(w,0,None))
    a=np.array([f(F['p']+(M@z)*s) for z in rng.standard_normal((n,len(s)))]); return f(F['p']),a.std(),(a<0).mean()
def run(des,f):
    d=load(f); o=parse(des); n=len(o['tdb'])
    # station weights: 0.5" base, sqrt(N per night per station) de-weighting
    key=[f"{c}{int(t)}" for c,t in zip(o['code'],o['tdb'])]; from collections import Counter; c=Counter(key)
    sg=np.array([0.5*max(1,np.sqrt(c[k]/4)) for k in key]); 
    print(des,'nobs',n,'arc',np.ptp(o['tdb']),flush=True)
    p0=None
    for mode in (['grav','A1A2','COA1A2'] if d['el'][1]<3 else ['grav','COA1A2']):
        F=fit(d,o,mode,sg,p0=None if p0 is None else np.r_[p0,1e-10,1e-10]); 
        if mode=='grav': p0=F['p']
        a,s,fo=orig(d,F); print(f"  {mode:7s} used {F['m'].sum()} chi2 {F['chi2']:.1f}/{F['dof']} rms {F['rms']:.2f} orig {a:.1f} +- {s:.1f} open {fo:.2f}",' '.join(f'A{i+1}={F["p"][6+i]:.2e}+-{F["C"][6+i,6+i]**.5:.1e}' for i in range(len(F['p'])-6)),flush=True)
    return d,o,F
if __name__=='__main__':
    import glob
    N={json.load(open(f))['object']['fullname']:f for f in glob.glob('dl/*.json')}
    for x in sys.argv[1:]:
        try: run(x,[f for n,f in N.items() if n.startswith(x+' ') or n==x or x[2:] in n and x[0]=='A'][0])
        except Exception as e: print(x,'FAILED',repr(e)[:300],flush=True)
