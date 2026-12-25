import numpy as np
from orig import *
def go(s):
    X,ep=clones(s,30);sim=base();sim.integrate(ep-2461400.5);addc(sim,X,ep);sim.integrate(2461200.5-2461400.5)
    o=[p.orbit(primary=sim.particles[0]) for p in sim.particles[8:]]
    r=np.array([[x.a*(1-x.e),x.e,*np.degrees([x.inc,x.Omega,x.omega]),x.T+2461400.5] for x in o]);print(s,r[0].round(4),'sd',r.std(0).round(4))
for s in ['2013 T2','2026 SK30']: go(s)
