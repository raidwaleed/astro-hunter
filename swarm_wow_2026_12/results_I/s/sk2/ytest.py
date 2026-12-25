from sim import *
import reboundx,warnings
# does the drift force really deliver the da/dt asked for? Sun + test particle only
for integ in('whfast','ias15'):
    s=rebound.Simulation();s.G=1.;s.add(m=GMS);s.N_active=1;s.add(a=1.5216,e=.214,primary=s.particles[0]);s.integrator=integ;s.dt=3.
    rx=reboundx.Extras(s);f=rx.load_force('modify_orbits_forces');rx.add_force(f);s.particles[1].params['tau_a']=1.52/(1e-2/(365.25e6))
    s.integrate(2000*365.25);print(integ,'da/dt got %.3e au/Myr (asked 1e-2)'%((s.particles[1].orbit(primary=s.particles[0]).a-1.5216)/2e-3))
