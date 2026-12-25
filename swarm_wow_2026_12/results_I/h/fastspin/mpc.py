import sys,json,os,time,requests,warnings; warnings.filterwarnings('ignore')
from ps2 import *; from ps2 import _l
from astropy.time import Time
from astropy.coordinates import get_body_barycentric,solar_system_ephemeris
EL=None
def elem(num):
    global EL
    if EL is None:
        import pyarrow.parquet as pq
        cols=pq.ParquetFile('../../shared/sbdb.parquet').schema.names
        c=[x for x in ['pdes','epoch','a','e','i','om','w','ma','H','class'] if x in cols]; EL=pd.read_parquet('../../shared/sbdb.parquet',columns=c).set_index('pdes')
    return EL.loc[str(num)]
def kep(el,jd):
    a,e=float(el.a),float(el.e); i,O,w=[np.radians(float(el[k])) for k in ('i','om','w')]
    M=np.radians(float(el.ma))+0.01720209895*a**-1.5*(jd-float(el.epoch)); E=M+e*np.sin(M)
    for _ in range(30): E=E-(E-e*np.sin(E)-M)/(1-e*np.cos(E))
    x=a*(np.cos(E)-e); y=a*np.sqrt(1-e*e)*np.sin(E)
    P=np.array([np.cos(w)*np.cos(O)-np.sin(w)*np.sin(O)*np.cos(i),np.cos(w)*np.sin(O)+np.sin(w)*np.cos(O)*np.cos(i),np.sin(w)*np.sin(i)])
    Q=np.array([-np.sin(w)*np.cos(O)-np.cos(w)*np.sin(O)*np.cos(i),-np.sin(w)*np.sin(O)+np.cos(w)*np.cos(O)*np.cos(i),np.cos(w)*np.sin(i)])
    return x[:,None]*P+y[:,None]*Q   # ecliptic J2000
def fetch(num):
    fn=f'dl/mpc_{num}.json'
    if not os.path.exists(fn) or os.path.getsize(fn)<100:
        for k in range(3):
            try:
                r=requests.get("https://data.minorplanetcenter.net/api/get-obs",json={"desigs":[str(num)],"output_format":["ADES_DF"]},timeout=40,headers={"User-Agent":"python-research-client"})
                if r.ok: open(fn,'w').write(r.text); break
            except requests.RequestException as e: err=e
            time.sleep(3)
        else: raise RuntimeError('MPC failed')
    d=pd.DataFrame(json.load(open(fn))[0]['ADES_DF']); return d
def load(num,minyr=2010):
    d=fetch(num); d['m']=pd.to_numeric(d.mag,errors='coerce'); d=d[d.m.notna()&d.band.notna()&d.obstime.notna()&(d.stn!='258')].copy()
    d['s']=pd.to_numeric(d.rmsmag,errors='coerce') if 'rmsmag' in d else np.nan
    t=Time([x.rstrip('Z') for x in d.obstime],format='isot',scale='utc'); d['jd']=t.tdb.jd; d=d[d.jd>2451545+365.25*(minyr-2000)]
    # exposure mid times as reported
    e=get_body_barycentric('earth',Time(d.jd.values,format='jd',scale='tdb')); s=get_body_barycentric('sun',Time(d.jd.values,format='jd',scale='tdb'))
    g=(e.xyz-s.xyz).to_value('au').T; eps=np.radians(23.4392911)
    E=np.c_[g[:,0],g[:,1]*np.cos(eps)+g[:,2]*np.sin(eps),-g[:,1]*np.sin(eps)+g[:,2]*np.cos(eps)]
    el=elem(num); lt=0
    for _ in range(3):
        r=kep(el,d.jd.values-lt); D=r-E; dd=np.linalg.norm(D,axis=1); lt=dd*AU_D
    rr=np.linalg.norm(r,axis=1); u=D/dd[:,None]; v=r/rr[:,None]; al=np.arccos(np.clip((u*v).sum(1),-1,1)); b=u+v; 
    d['lam']=np.arctan2(b[:,1],b[:,0]); d['adeg']=np.degrees(al); d['t']=d.jd-lt-2455197.5; d['mr']=d.m-5*np.log10(rr*dd)
    d['grp']=d.stn+'_'+d.band; c=d.grp.value_counts(); d=d[d.grp.isin(c[c>=20].index)]
    return d.reset_index(drop=True)
def design(d):
    G=pd.get_dummies(d.grp).values.astype(float); l=2*d.lam.values
    return np.c_[G,d.adeg/20,np.exp(-d.adeg/3),np.cos(l),np.sin(l)]
def fitclip(d):
    # group scatter weights + clipping
    for it in range(5):
        X=design(d); 
        if it==0: sg=np.ones(len(d))*0.15
        c,*_=np.linalg.lstsq(X/sg[:,None],d.mr.values/sg,rcond=None); res=d.mr.values-X@c
        g=pd.Series(res).groupby(d.grp.values).transform(lambda x:max(0.03,1.4826*np.median(abs(x-np.median(x))))).values
        k=abs(res)<3.5*g; d=d[k].reset_index(drop=True); sg=g[k]
        c=d.grp.value_counts(); kk=d.grp.isin(c[c>=15].index).values; d=d[kk].reset_index(drop=True); sg=sg[kk]
    w=1/sg**2; w/=w.sum(); X=design(d); Q,_=np.linalg.qr(X*np.sqrt(w)[:,None]); A=Q/np.sqrt(w)[:,None]; y=d.mr.values-A@(A.T@(w*d.mr.values))
    return d,w,A,y,sg
def scan(d,w,A,y,f0,f1,ov=4):
    t=d.t.values-d.t.mean(); T=np.ptp(t); df=1/(ov*T); nf=int((f1-f0)/df); R=[]
    for s in (1,-1):
        o=np.empty(nf,np.float32); _l.scan(len(t),A.shape[1],t.copy(),(-2*s*d.lam.values).copy(),w.astype('f4'),y.astype('f4'),np.ascontiguousarray(A.T).astype('f4'),f0,df,nf,o); R.append(o)
    return f0+df*np.arange(nf),np.array(R)
def check(num,f,width=0.004,wide=1.5):
    d=load(num); d,w,A,y,sg=fitclip(d); n=len(d)
    fr,R=scan(d,w,A,y,f-wide,f+wide); M=R.max(0); near=abs(fr-f)<width; i=np.where(near)[0][M[near].argmax()]
    chi=lambda r:-n/2*np.log10(1-r)
    far=M[~near]; j=M.argmax()
    return dict(num=num,n=n,sig=np.median(sg),f=f,fm=fr[i],lnear=chi(M[i]),lmaxfar=chi(far.max()),amp=2*np.sqrt(2*M[i]*(w*y*y).sum()),fbest=fr[j],sense=1 if R[0,i]>R[1,i] else -1,T=np.ptp(d.t))
if __name__=='__main__':
    for a in sys.argv[1:]:
        n,P=a.split(':')
        try:
            r=check(int(n),48/float(P)); print({k:(round(float(v),5) if k!='num' else v) for k,v in r.items()},flush=True)
        except Exception as e: print(n,'FAILED',repr(e)[:200])
