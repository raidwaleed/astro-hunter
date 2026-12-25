import sys;from sim import *
# run.py file n yrs sign mode out ; mode: base,gr,nomars,yark
fast=len(sys.argv)>7
f,n,Y,sg,mode,out=sys.argv[1],int(sys.argv[2]),float(sys.argv[3]),int(sys.argv[4]),sys.argv[5],sys.argv[6]
t0,xv=clones(f,n); da=np.zeros(n+1)
if mode=='yark':  # nominal + da/dt grid, au/Myr
    da=np.array([-1e-2,-5e-3,-3e-3,-1e-3,0,1e-3,3e-3,5e-3,1e-2]*((n+1)//9+1))[:n+1]
pl=planets(t0)
if fast:
    me,mm=GM['ear'],GM['moo'];pl['ear']=(me*pl['ear']+mm*pl['moo'])/(me+mm);GM['ear']=me+mm;del pl['moo']
s=build(pl,xv,('mar',) if mode=='nomars' else ())
if mode in('gr','yark'):
    import reboundx;rx=reboundx.Extras(s);g=rx.load_force('gr_potential');g.params['c']=173.144632674;rx.add_force(g)
    if mode=='yark':
        mo=rx.load_force('modify_orbits_forces');rx.add_force(mo);na=s.N_active
        for k in range(n+1):
            if da[k]: s.particles[na+k].params['tau_a']=1.52/(da[k]/(365.25e6))
s.integrator='whfast' if fast else 'ias15'
if fast: s.dt=float(sys.argv[7])*sg;s.ri_whfast.safe_mode=0;s.ri_whfast.corrector=0
na=s.N_active;N=s.N;ix=[list(pl).index('mar')+1]+list(range(na,N))
T=np.arange(0,Y+.1,10.)*365.25*sg;L=np.zeros((len(T),len(ix)));A=np.zeros_like(L);Ec=np.zeros_like(L);I=np.zeros_like(L);Om=np.zeros_like(L);w=np.zeros_like(L)
c0=time.time()
for j,t in enumerate(T):
    s.integrate(t,exact_finish_time=0 if fast else 1);
    for k,i in enumerate(ix):
        o=s.particles[i].orbit(primary=s.particles[0]);L[j,k]=o.l;A[j,k]=o.a;Ec[j,k]=o.e;I[j,k]=o.inc;Om[j,k]=o.Omega;w[j,k]=o.omega
    if j%200==0: print(j,time.time()-c0,flush=True)
np.savez(out,T=T/365.25,th=np.degrees(L[:,1:]-L[:,:1])%360,a=A,e=Ec,i=I,Om=Om,w=w,da=da)
