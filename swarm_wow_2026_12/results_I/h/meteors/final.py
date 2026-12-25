import sys; sys.path.insert(0,'.')
from lead import *
from scipy.optimize import minimize
d=data(); L=d.scl.values.astype(float);B=d.bet.values.astype(float);V=d.vg.values.astype(float);S=d.sol.values.astype(float)
IT=d.iau.values<0; rng=np.random.default_rng(5)
for nm,sol,l,b,v in (('A',338.7,239.1,64.1,42.6),('B',198.1,287.1,51.9,51.4),('C',178.2,307.7,51.3,47.7),('D',132.8,245.9,-38.3,56.4),('E',206.8,289.4,-31.3,62.4),('G',63,304.6,55.2,46.3),('J',343.7,253.5,50.5,52.6),('K',158,242.7,58.9,45.7)):
    for _ in range(8):
        k=IT&(sep(l,b,L,B)<2.)&(np.abs(V/v-1)<.045)&(np.abs((S-sol+180)%360-180)<1.5); m=d[k]
        x=np.radians(L[k]);y=np.radians(B[k]); u=np.array([np.cos(y)*np.cos(x),np.cos(y)*np.sin(x),np.sin(y)]).mean(1); l=np.degrees(np.arctan2(u[1],u[0]))%360; b=np.degrees(np.arcsin(u[2]/np.linalg.norm(u))); v=np.median(V[k])
        sol=(sol+np.median((S[k]-sol+180)%360-180))%360
    ds=(S-sol+180)%360-180; near=(np.abs(ds)<1.5)
    r=sep(l,b,L,B); vc=np.abs(V/v-1)<.045
    # two independent backgrounds: ring 4-10deg same nights; same radiant other dates scaled
    ring=IT&near&vc&(r>4)&(r<10); f=(1-np.cos(np.radians(2)))/(np.cos(np.radians(4))-np.cos(np.radians(10)))
    core=IT&vc&(r<2); off=core&(np.abs(ds)>4)&(np.abs(ds)<16); ref=IT&(r>4)&(r<14)&(np.abs(V/v-1)<.25); roff=ref&(np.abs(ds)>4)&(np.abs(ds)<16)
    n=k.sum(); e1=ring.sum()*f; e2=off.sum()*(ref&near).sum()/roff.sum(); e=max(e1,e2)
    # timing FWHM
    t=ds[core&(np.abs(ds)<8)]; w=.5
    nl=lambda p:-np.sum(np.log(p[2]**2/(1+p[2]**2)*np.exp(-.5*((t-p[0])/p[1])**2)/abs(p[1])/2.5066+1/(1+p[2]**2)/16))
    o=minimize(nl,[0,.6,1],method='Nelder-Mead',options=dict(maxiter=2000)).x
    yrs=[]
    for y in range(2019,2027):
        j=(d.yr==y).values; ey=max(e*(ref&near&j).sum()/(ref&near).sum(),.02); ny=(k&j).sum(); yrs.append((y,int(ny),round(ey,2),f'{poisson.sf(ny-1,ey):.0e}'))
    q=[m.q.median(),min(m.e.median(),1),m.i.median(),cm(m.node.astype(float)),cm(m.peri.astype(float))]
    D=dsh(q[0],q[1],q[2],q[3],q[4],m.q.values,np.minimum(m.e.values,1.2),m.i.values,m.node.values,m.peri.values)
    dv=float(1.4826*np.median(np.abs(V[k]-v)))
    N=5e5*30 # effective independent cells x trials, generous
    p=poisson.sf(n-1,e)
    print(f'{nm} sol {sol:.2f} peak {sol+o[0]:.2f} FWHM {abs(o[1])*2.355:.2f}d  ra {cm(m.ra.astype(float)):.1f} dec {m.dec.median():.1f} scl {l:.1f} bet {b:.1f} vg {v:.2f} (MADsig {dv:.2f}) n {n} ring {e1:.1f} dates {e2:.1f} p {p:.1e} global {min(1,p*N):.1e}')
    print('   ',yrs); print(f'    q {q[0]:.3f} e {q[1]:.3f} i {q[2]:.1f} O {q[3]:.1f} w {q[4]:.1f}; DSH<.1 {np.mean(D<.1):.2f} <.2 {np.mean(D<.2):.2f} radiant err {m.er.median():.2f} nights {m.id.str[:8].nunique()} cams {len(set(",".join(m.sta).split(",")))} e>1 {np.mean(m.e>1):.2f}; hyper/ell: med 1/a {np.median(1/m.a):.3f}')
    m[['id','sol','ra','dec','vg','q','e','i','peri','node','sta']].to_csv(f'members_{nm}.csv',index=False)
