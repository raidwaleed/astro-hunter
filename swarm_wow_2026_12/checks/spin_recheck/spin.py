# own check of the spin of an asteroid from Minor Planet Center magnitudes, written without the hunt's code
import sys,json,subprocess,io,re,os,numpy as np,pandas as pd
n=sys.argv[1]; D=sys.argv[2]; P0=float(sys.argv[3])
f=f'{D}/{n}.json'
if not os.path.exists(f):
    subprocess.run(['curl','-s','-m','50','-X','GET','-H','Content-Type: application/json','-d',json.dumps({"desigs":[n],"output_format":["ADES_DF"]}),'https://data.minorplanetcenter.net/api/get-obs','-o',f])
j=json.load(open(f)); d=pd.DataFrame(j[0]['ADES_DF'])
d['mag']=pd.to_numeric(d.mag,errors='coerce'); d=d[d.mag.notna()&d.obstime.notna()&(d.stn!="258")]; d=d[d.obstime.str[:4].astype(int)>=2000]
d['jd']=pd.to_datetime(d.obstime,utc=True,format='ISO8601').map(lambda t:t.timestamp()/86400+2440587.5)
g=f'{D}/{n}_h.txt'
if not os.path.exists(g):
    a,b=d.jd.min()-3,d.jd.max()+3
    subprocess.run(['curl','-s','-m','50','-G','https://ssd.jpl.nasa.gov/api/horizons.api','--data-urlencode','format=text','--data-urlencode',f"COMMAND='{n};'",'--data-urlencode',"EPHEM_TYPE='OBSERVER'",'--data-urlencode',"CENTER='500@399'",'--data-urlencode',f"START_TIME='JD{a:.1f}'",'--data-urlencode',f"STOP_TIME='JD{b:.1f}'",'--data-urlencode',"STEP_SIZE='2 d'",'--data-urlencode',"QUANTITIES='18,19,20,31,43'",'--data-urlencode',"CSV_FORMAT='YES'",'--data-urlencode',"CAL_FORMAT='JD'",'-o',g])
t=open(g).read(); L=[[x.strip() for x in l.split(',')] for l in t.split('$$SOE')[1].split('$$EOE')[0].strip().splitlines()]
E=np.array([[float(v) for v in (l[0],*[x for x in l[3:] if x])] for l in L]) # jd, hlon,hlat, r,rdot, delta,deldot, olon,olat, phase,pablon,pablat
u=lambda c:np.interp(d.jd,E[:,0],np.unwrap(np.radians(E[:,c])))
r,de,al=[np.interp(d.jd,E[:,0],E[:,c]) for c in (3,5,9)]; pab=u(10)
d['y']=d.mag-5*np.log10(r*de); d['al']=al; d['t']=d.jd-de*499.004784/86400; d['pab']=pab/(2*np.pi)
d['grp']=d.stn.astype(str)+'_'+d.band.fillna('').astype(str); c=d.grp.value_counts(); d=d[d.grp.isin(c[c>=15].index)].copy()
for it in range(4):
    X=pd.get_dummies(d.grp).to_numpy(float); al=d.al.to_numpy(); X=np.c_[X,al,np.exp(-al/2.)]
    co=np.linalg.lstsq(X,d.y,rcond=None)[0]; res=d.y-X@co; s=res.groupby(d.grp).transform(lambda v:1.4826*np.median(np.abs(v-np.median(v)))+.02)
    k=np.abs(res)<3.5*s; w=(1/s**2).to_numpy()
    if k.all(): break
    d=d[k].copy()
X=pd.get_dummies(d.grp).to_numpy(float); X=np.c_[X,d.al,np.exp(-d.al/2.)]; W=np.sqrt(w)[:,None]
Q,_=np.linalg.qr(X*W); y=(d.y.to_numpy()*W[:,0]); y=y-Q@(Q.T@y); N=len(d); T=d['t'].to_numpy(); T0=T.mean(); pb=d['pab'].to_numpy(); print(n,'points',N,'years',round(np.ptp(T)/365.25,1),'rms',round(float(np.sqrt(np.mean((y/W[:,0])**2))),3))
def scan(F,sg,yy):
    out=np.empty(len(F)); h=W[:,0]
    for i in range(0,len(F),1500):
        ph=2*np.pi*(np.outer(F[i:i+1500],T-T0)+sg*2*pb); C=np.cos(ph)*h; S=np.sin(ph)*h
        cc=(C*C).sum(1);ss=(S*S).sum(1);cs=(C*S).sum(1);a=C@yy;b=S@yy; D_=cc*ss-cs*cs
        out[i:i+1500]=(a*a*ss-2*a*b*cs+b*b*cc)/D_
    return out/(yy@yy)
f0=48/P0; df=1/np.ptp(T)/4; rng=np.random.default_rng(1)
F=np.arange(f0-1.6,f0+1.6,df)
for sg in (1,-1):
    p=scan(F,sg,y); i=p.argmax(); q=p.copy(); q[np.abs(F-F[i])<.02]=0; j=q.argmax()
    print(' sense',sg,'best P',round(48/F[i],5),'h power',round(p[i],3),'log10p',round(N/2*np.log10(1-p[i]),1),'| next P',round(48/F[j],5),round(N/2*np.log10(1-q[j]),1),'| amp p-p',round(2*np.sqrt(2*p[i]*(y@y)/(W[:,0]**2).sum()),3))
z=[]
for m in range(3):
    yy=y.copy()
    for gn in d.grp.unique(): q=np.where(d.grp==gn)[0]; yy[q]=y[rng.permutation(q)]
    z.append(round(N/2*np.log10(1-scan(F,1,yy).max()),1))
print(' scrambled',z)
