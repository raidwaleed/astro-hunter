# independent check of the giant 120581932685904128: LAMOST velocities alone, and Gaia astrometry period scan from raw CSV
import os; os.environ['OPENBLAS_NUM_THREADS']='1'
import io,zipfile,numpy as np,pandas as pd,re
from scipy.optimize import least_squares
H='/tmp/claude-0/s/552795760201/scratchpad/wow/h/lamosttd/'
raw=open(H+'ep.bin','rb').read()
d=pd.read_csv(io.BytesIO(raw)); d=d[d.source_id==120581932685904128]; print(len(d),'transits')
f=lambda s:np.array([float(x) if x.strip() not in('null','NaN','') else np.nan for x in str(s).strip('()[]').split(',')])
t=[];x=[];s=[];psi=[];pf=[]
for r in d.itertuples():
    c=f(r.centroid_pos_al);e=f(r.centroid_pos_error_al);g=np.isfinite(c)&np.isfinite(e)&(e<3)
    c,e=c[g],e[g]; m=np.median(c); g=abs(c-m)<4*max(1.48*np.median(abs(c-m)),.05); c,e=c[g],e[g]
    if len(c)<4: continue
    o=np.array([float(z) for z in str(r.obs_time_tcb).strip('()').split(',')])
    t.append((o.mean()+float(r.obs_time_bary_corr))/86400e9); x.append(c.mean()); s.append(np.hypot(c.std(ddof=1)/len(c)**.5,.03)); psi.append(np.radians(np.mean(f(r.scan_pos_angle)))); pf.append(r.parallax_factor_al)
t,x,s,psi,pf=map(np.array,(t,x,s,psi,pf)); g=np.isfinite(t+x+s+psi+pf); t,x,s,psi,pf=[z[g] for z in(t,x,s,psi,pf)]; print('used',len(t),'t range',t.min(),t.max())
T=(t-t.mean())/365.25; S,C=np.sin(psi),np.cos(psi); M=np.c_[S,C,T*S,T*C,pf]
def chi(P,h=2):
    cols=[M]
    for k in range(1,h+1):
        a=2*np.pi*k*t/P; cols.append(np.c_[np.cos(a)*S,np.sin(a)*S,np.cos(a)*C,np.sin(a)*C])
    A=np.hstack(cols)/s[:,None]; q=np.linalg.lstsq(A,x/s,rcond=None)[0]; return np.sum((x/s-A@q)**2),q
c0=np.linalg.lstsq(M/s[:,None],x/s,rcond=None); print('no orbit chi2',c0[1],'n',len(x))
for h in(1,2):
    Ps=1/np.linspace(1/1200,1/15,9000); y=np.array([chi(P,h)[0] for P in Ps]); i=y.argsort(); print('harm',h,'best P',Ps[i[0]],y[i[0]]); g=[k for k in i if abs(Ps[k]/Ps[i[0]]-1)>.05][:1]; print('  next',Ps[g[0]],y[g[0]])
v=pd.read_csv(H+'lead1_rv.csv'); print(v[['tv','v','sv']].to_string())
def kep(p,tv):
    P,K,e,w,tp,g=p; m=2*np.pi*(tv-tp)/P; E=m+0
    for _ in range(60): E=E-(E-e*np.sin(E)-m)/(1-e*np.cos(E))
    nu=2*np.arctan2(np.sqrt(1+e)*np.sin(E/2),np.sqrt(1-e)*np.cos(E/2)); return g+K*(np.cos(nu+w)+e*np.cos(w))
best=None
for P in np.arange(125,135,1.):
  for w in(0,2,4):
    for q in(0,.33,.66):
      r=least_squares(lambda p:(kep(p,v.tv.values)-v.v.values)/v.sv.values,[P,24,.1,w,58000+q*P,-57],bounds=([100,1,0,-10,57000,-200],[160,100,.8,10,59000,100]))
      if best is None or r.cost<best.cost: best=r
P,K,e=best.x[:3]; cov=np.linalg.pinv(best.jac.T@best.jac)**1; print('RV only P K e',best.x[:3],np.sqrt(np.diag(cov))[:3],'chi2',2*best.cost); print('f(M)',1.0361e-7*(1-e*e)**1.5*K**3*P)
