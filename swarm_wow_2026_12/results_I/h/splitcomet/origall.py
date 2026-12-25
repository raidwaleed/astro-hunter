import pandas as pd,numpy as np,rebound,time
from orig import base,GM
d=pd.read_parquet('lp.parquet');a=d.q/(1-d.e)
s=d[((d.e>=1)|(a>34))&(d.epoch>2341972)&d.tp.notna()].sort_values('epoch',ascending=False).reset_index(drop=True)
s['e']=np.where(s.e==1,1-1e-6*s.q,s.e)
sim=base();sim.integrator='mercurius';sim.dt=-4.0;sim.integrator='ias15'
n=len(s);k=0;out=np.full((n,5),np.nan);act=[];t0=time.time();order=[]
print(n,flush=True)
t=0.
while k<n or act:
    # stop at next epoch or in 5 y
    nt=sim.t-365.25*5
    if k<n: nt=max(nt,min(sim.t,s.epoch[k]-2461400.5))
    if nt<sim.t: sim.integrate(nt)
    while k<n and s.epoch[k]-2461400.5>=sim.t-0.5:
        r=s.iloc[k];aa=r.q/(1-r.e);M=np.sqrt(GM/abs(aa)**3)*(sim.t+2461400.5-r.tp)
        sim.add(primary=sim.particles[0],m=0,a=aa,e=r.e,inc=np.radians(r.i),Omega=np.radians(r.om),omega=np.radians(r.w),M=M);act.append(k);k+=1
    sim.N_active=8
    rm=[j for j,c in enumerate(act) if s.epoch[c]-2461400.5-sim.t>365.25*200]
    if rm:
        com=sim.com(last=8)
        for j in rm[::-1]:
            o=sim.particles[8+j].orbit(primary=com);out[act[j]]=[1/o.a,o.a*(1-o.e),np.degrees(o.inc),np.degrees(o.Omega)%360,np.degrees(o.omega)%360]
            sim.remove(8+j);act.pop(j)
        sim.N_active=8
        if len(rm)>3 or k==n: print(round(sim.t/365.25),k,len(act),round(time.time()-t0),flush=True)
s[['ia','q0','i0','om0','w0']]=out;s.to_parquet('orig.parquet');print('done')
