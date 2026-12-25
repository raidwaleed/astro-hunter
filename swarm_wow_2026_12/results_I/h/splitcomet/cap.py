import numpy as np,sys,time,pickle
from orig import base,addc,clones,GM
S=sys.argv[3].split(',');nc=int(sys.argv[1]);Y=float(sys.argv[2]);tag=sys.argv[4]
sim=base();lab=[];C={}
for s in S: 
    X,ep=clones(s,nc);C[s]=(X,ep)
order=sorted(S,key=lambda s:-C[s][1])
for s in order:
    X,ep=C[s];sim.integrate(ep-2461400.5,exact_finish_time=1);addc(sim,X,ep);lab+=[s]*len(X)
    if tag=='ng':  # extra clones with a shifted, stand-in for non-gravitational drift
        Z=np.repeat(X[:1],20,0);a=Z[:,1]/(1-Z[:,0])+np.linspace(-.004,.004,20);Z[:,0]=1-Z[:,1]/a;addc(sim,Z,ep);lab+=[s+'~a']*20
lab=np.array(lab);T=np.arange(0,Y+1,20.);E=np.full((len(T),len(lab),5),np.nan);t0=time.time()
sim.integrator='mercurius';sim.dt=-1.5
for j,t in enumerate(T):
    if j: sim.steps(int(round((sim.t+t*365.25)/1.5)))
    su=sim.particles[0]
    for k in range(len(lab)):
        o=sim.particles[8+k].orbit(primary=su);E[j,k]=[o.a*(1-o.e),o.e,o.inc,o.Omega,o.omega]
    if j%10==0: np.savez(f'cap_{tag}.npz',E=E,T=T,lab=lab,done=j);print(t,round(time.time()-t0),flush=True)
np.savez(f'cap_{tag}.npz',E=E,T=T,lab=lab,done=len(T));print('done')
