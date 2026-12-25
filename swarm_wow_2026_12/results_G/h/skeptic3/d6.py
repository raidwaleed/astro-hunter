# transit shape: which stellar density? batman-free own model: uniform/quad LD via batman
import numpy as np, batman
from scipy.optimize import minimize
P=3.969451;T0=2181.110088
z=np.load('D_ts.npz');z2=np.load('D_1.1.npz')
for nm,z in (('SPOC',z),('cut1.1',z2)):
    t,y=z['t'],z['y'];ph=(t-T0+P/2)%P-P/2; k=abs(ph)<.25; ph,y=ph[k],y[k]; s=y[abs(ph)>.06].std(); 
    def model(rp,ar,b,u=(.3,.25),dil=1.):
        p=batman.TransitParams();p.t0=0;p.per=P;p.rp=rp;p.a=ar;p.inc=np.degrees(np.arccos(b/ar));p.ecc=0;p.w=90;p.u=u;p.limb_dark='quadratic'
        m=batman.TransitModel(p,ph.astype(float),supersample_factor=5,exp_time=.0104);return 1+(m.light_curve(p)-1)*dil
    base=((y-1)**2).sum()/s**2; print(nm,'n',len(y),'sigma %.0f ppm'%(s*1e6),'dchi2 flat',end=' ')
    # hosts: M,R, flux fraction of total light in T band
    G=dict(A=12.0856,B=15.8028,C=16.0865,bg=16.9025); T={'A':G['A']-.43,'B':G['B']-.95,'C':G['C']-.95,'bg':G['bg']-.5}
    F={q:10**(-.4*T[q]) for q in T}; tot=F['A']+F['B']+F['bg']+.6*F['C']
    for host,(M,R,u) in dict(A=(.85,1.17,(.25,.3)),B=(.60,.57,(.4,.2)),C=(.575,.557,(.4,.2)),bg=(.9,1.0,(.3,.3))).items():
        ar=(6.674e-11*M*1.989e30*(P*86400)**2/4/np.pi**2)**(1/3)/(R*6.957e8); d=F[host]/tot*(.6 if host=='C' else 1); best=(1e9,)
        for b in np.arange(0,1.5,.04):
            # linear-ish: scan rp
            for rp in np.geomspace(.01,.8,45):
                if b>1+rp: continue
                m=model(rp,ar,b,u,d);off=(y-m).mean();c=((y-m-off)**2).sum()/s**2
                if c<best[0]: best=(c,b,rp)
        c,b,rp=best; print('\n  ',host,'a/R %.1f light frac %.4f chi2-flat %.1f b=%.2f rp/rs=%.3f Rp=%.2f Rearth = %.2f RJ'%(ar,d,c-base,b,rp,rp*R*109.1,rp*R*109.1/11.21),end='')
    print()
