"""Transit fit (batman, circular orbit) with free stellar density: is the density that of the host?  usage: fit.py tic p t0 dur [pixel]"""
import sys,numpy as np,pandas as pd,batman,measure as M,json
from lc import load_star
from scipy.optimize import minimize
tic=int(sys.argv[1]);p0,t00,dur=map(float,sys.argv[2:5])
R=pd.read_pickle('vet.jsonl.pkl').set_index('tic').loc[tic]
m,s=load_star(tic,[],'cache')
# epoch near mid-data decorrelates P and T0
c=M.clean_masked(s,'det',p0,t00,dur);red=max(1,M.measure(s,p0,t00,dur)['red'])
t,r,e=(np.concatenate([x[k] for x in c]) for k in (1,2,3));e=e*red
n0=round((np.average(t,weights=1/e**2)-t00)/p0);w=3.5*dur
k=np.abs(M.phase_d(t,p0,t00))<w;t,r,e=t[k],r[k],e[k]
cyc=np.round((t-t00)/p0)-n0
def model(q):
    P,T,rp,lr,b=q;a=(10**lr*(P/365.25)**2)**(1/3)*215.03   # density in solar units
    if not(0<rp<.4 and 0<=b<1+rp and a>1.2):return None
    x=batman.TransitParams();x.t0=0.;x.per=P;x.rp=rp;x.a=a;x.inc=np.degrees(np.arccos(min(1,b/a)));x.ecc=0;x.w=90;x.u=[.25,.3];x.limb_dark='quadratic'
    return batman.TransitModel(x,t-T-cyc*P,supersample_factor=5,exp_time=10/1440.).light_curve(x)-1
def lp(q):
    y=model(q)
    if y is None or not -2<q[3]<3:return -1e30
    A=np.sum((r-y)/e**2)/np.sum(1/e**2)
    return -.5*np.sum(((r-y-A)/e)**2)
import emcee
d=M.box(*[np.concatenate([x[k] for x in c]) for k in (1,2,3)],p0,t00,dur)[0]
rho=R.mass/R.rad**3
q0=np.array([p0,t00+n0*p0,np.sqrt(max(d,1e-5)),np.log10(rho),.3])
rng=np.random.default_rng(1);P0=q0+rng.normal(size=(24,5))*[p0*dur/5000,dur/20,.002,.1,.1];P0[:,4]=np.abs(P0[:,4])
S=emcee.EnsembleSampler(24,5,lp,moves=[(emcee.moves.DEMove(),.8),(emcee.moves.DESnookerMove(),.2)]);S.run_mcmc(P0,900);f=S.get_chain(discard=400,flat=True)
g=lambda x:'%.5g +%.2g -%.2g'%(np.median(x),*(np.percentile(x,84)-np.median(x),np.median(x)-np.percentile(x,16)))
print(tic,'P',g(f[:,0]),'T0',np.round(np.median(f[:,1]),4),'+-',np.round(f[:,1].std(),4),'rp/rs',g(f[:,2]),'b',g(f[:,4]),'log rho',g(f[:,3]),'host %.2f'%np.log10(rho),'P(rho>=host/2)=%.2f'%np.mean(f[:,3]>np.log10(rho/2)),'Rp QLP depth',g(109.08*R.rad*f[:,2]/np.sqrt(.9)))
