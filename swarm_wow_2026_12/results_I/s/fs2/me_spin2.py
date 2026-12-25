import json,sys,numpy as np,requests,pandas as pd,time
from astropy.time import Time
n,P0=sys.argv[1],float(sys.argv[2])
r=json.load(open(f'obs_{n}.json'))[0]['ADES_DF']
d=pd.DataFrame(r); d['m']=pd.to_numeric(d.mag,errors='coerce')
d=d[d.m.notna()&(d.stn!='258')&d.band.notna()&~d.stn.isin(['C51','C57','T09'])]
d=d[d.obstime.str[:4].astype(int)>=2003]
d['jd']=Time(list(d.obstime.str.rstrip('Z')),format='isot',scale='utc').tdb.jd
d['jd']+=pd.to_numeric(d.exp,errors='coerce').fillna(0)*0
# geometry: Horizons daily geocentric table, interpolated
t0,t1=Time(d.jd.min()-5,format='jd').iso[:10],Time(d.jd.max()+5,format='jd').iso[:10]
q=requests.get('https://ssd.jpl.nasa.gov/api/horizons.api',params=dict(format='text',COMMAND=f"'{n};'",OBJ_DATA='NO',EPHEM_TYPE='OBSERVER',CENTER="'500@399'",START_TIME=f"'{t0}'",STOP_TIME=f"'{t1}'",STEP_SIZE="'2d'",QUANTITIES="'19,20,43,31'",CAL_FORMAT='JD',CSV_FORMAT='YES',ANG_FORMAT='DEG'),timeout=60).text
b=q.split('$$SOE')[1].split('$$EOE')[0].strip().splitlines()
g=np.array([[float(x) if x.strip() not in('','*','m') else np.nan for x in l.split(',')[:11]] for l in b]); 
hd=[l for l in q.splitlines() if 'Date__' in l][0]; print(hd)
cols=[c.strip() for c in hd.split(',')]; ix=lambda k:[i for i,c in enumerate(cols) if c.startswith(k)][0]
f=lambda k:np.interp(d.jd,g[:,0],g[:,ix(k)])
rh,de,al=f('r'),f('delta'),f('phi')
t=d.jd.values-de*0.0057755183; y=d.m.values-5*np.log10(rh*de)
grp=(d.stn+'_'+d.band).values; u,c=np.unique(grp,return_counts=True); ok=np.isin(grp,u[c>=8]); t,y,al,grp=t[ok],y[ok],al[ok],grp[ok]; yr=d.obstime.str[:4].values[ok]
def nuis(grp,al):
    U=np.unique(grp); return np.column_stack([(grp==k)*1. for k in U]+[al/10,np.exp(-al/3)])
def scan(t,y,grp,al,fr,nh=1):
    N=nuis(grp,al); w=np.ones(len(y))
    for _ in range(4):
        c=np.linalg.lstsq(N*w[:,None],y*w,rcond=None)[0]; e=y-N@c; s=1.4826*np.median(abs(e-np.median(e))); w=1/np.maximum(1,abs(e)/(2.5*s))**.5
    k=abs(e)<4*s; t,y,N,w=t[k],y[k],N[k],w[k]
    Q,_=np.linalg.qr(N*w[:,None]); pr=lambda v:v-Q@(Q.T@v)
    Y=pr(y*w); S0=Y@Y; out=np.empty(len(fr)); T=t-t.mean()
    for i in range(0,len(fr),2000):
        ph=2*np.pi*np.outer(T,fr[i:i+2000]); C=np.cos(ph)*w[:,None]; S=np.sin(ph)*w[:,None]
        C-=Q@(Q.T@C); S-=Q@(Q.T@S)
        cc=(C*C).sum(0); ss=(S*S).sum(0); cs=(C*S).sum(0); yc=Y@C; ys=Y@S; D=cc*ss-cs**2
        out[i:i+2000]=(ss*yc**2+cc*ys**2-2*cs*yc*ys)/np.maximum(D,1e-9)
    n_=len(Y)-N.shape[1]; return (n_-2)/2*np.log10(1-out/S0),len(Y),s
F0=48/P0; print('n',len(y),'groups',len(np.unique(grp)),'span d',np.ptp(t).round())
fr=np.arange(F0-.02,F0+.02,2e-6) # fine
# blind: season-coherent is costly; full coherent grid 1..45 c/d
span=np.ptp(t); step=0.25/span
from astropy.timeseries import LombScargle
def blind(sel,y,lo=1,hi=45,top=6):
    # fast FFT periodogram on residuals after robust nuisance fit, then full simultaneous refit around the top 25 peaks
    ts,ys_,g_,a_=t[sel],y[sel],grp[sel],al[sel]; N=nuis(g_,a_); w=np.ones(len(ys_))
    for _ in range(4):
        c=np.linalg.lstsq(N*w[:,None],ys_*w,rcond=None)[0]; e=ys_-N@c; s=1.4826*np.median(abs(e-np.median(e))); w=1/np.maximum(1,abs(e)/(2.5*s))**.5
    k=abs(e)<4*s; df=0.2/np.ptp(ts); nf=int((hi-lo)/df)
    p=LombScargle(ts[k]-ts.mean(),e[k],dy=1/w[k]).power(lo+df*np.arange(nf),method='fast',assume_regular_frequency=True); F=lo+df*np.arange(nf); res=[]
    for _ in range(25):
        j=p.argmax(); q=np.linspace(F[j]-2*df,F[j]+2*df,41); l,m,s2=scan(ts,ys_,g_,a_,q); i=l.argmin()
        res.append((round(l[i],1),round(q[i],5),round(48/q[i],5))); p[max(0,j-int(.004/df)):j+int(.004/df)]=0
    return m,round(s2,3),sorted(res)[:top]
al_=np.ones(len(y),bool); T=time.time()
print('ALL',blind(al_,y)); print('claimed f2=',F0,time.time()-T,flush=True)
ps=np.array([g_[:3] in('F51','F52') for g_ in grp]); print('PS',blind(ps,y,F0-3,F0+3,3)); print('nonPS',blind(~ps,y,F0-3,F0+3,3))
rng=np.random.default_rng(1); ys=y.copy()
for k in np.unique(grp): j=np.where(grp==k)[0]; ys[j]=y[rng.permutation(j)]
print('SCRAMBLED',blind(al_,ys,F0-6,F0+6,1))
fb=np.arange(F0-.001,F0+.001,step/10); p,_,_=scan(t,y,grp,al,fb); fbst=fb[p.argmin()]; print('best',fbst,'P',48/fbst)
for nm,m in(('1/4',.25),('1/3',1/3),('1/2 (one per turn)',.5),('3/2',1.5),('2/3',2/3),('2',2),('3',3),('4',4)):
    # residual test: remove main then test
    pass
N=nuis(grp,al)
def amp(mults):
    X=np.column_stack([N]+[h(2*np.pi*fbst*m*(t-t.mean())) for m in mults for h in(np.cos,np.sin)]); w=np.ones(len(y))
    for _ in range(5):
        c=np.linalg.lstsq(X*w[:,None],y*w,rcond=None)[0]; e=y-X@c; s=1.4826*np.median(abs(e)); w=1/np.maximum(1,abs(e)/(2.5*s))**.5
    cov=np.linalg.inv((X*w[:,None]).T@(X*w[:,None]))*s**2; k=N.shape[1]
    return [(round(m,3),round(float(np.hypot(*c[k+2*i:k+2*i+2])),4),round(float(np.sqrt(cov[k+2*i,k+2*i])),4)) for i,m in enumerate(mults)],round(s,3)
print('semi-amps (mult of main freq)',amp([1])); 
for m in(.25,1/3,.5,2/3,.75,1.5,2,3): print(amp([1,m]))
