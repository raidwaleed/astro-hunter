# judge: trapezoid fits to TESS events, own photometry from pixel cutouts; mid-time, depth, durations
import sys; sys.path.insert(0,'.')
import numpy as np
from scipy.optimize import least_squares
from lc import phot,load
def Tflux(G,c): return 10**(-.4*(G-0.00522555*c**3+0.0891337*c**2-0.633923*c+0.0324473-20.44))
from scipy.special import erf
def apfrac(tic,s,r):
    d=load(tic,s); x,y=float(d['x']),float(d['y']); n=13; yy,xx=np.mgrid[:n,:n]; q=.62*2**.5
    g=.25*(erf((xx+.5-x)/q)-erf((xx-.5-x)/q))*(erf((yy+.5-y)/q)-erf((yy-.5-y)/q)); w=np.zeros((n,n))
    for a in np.linspace(-.45,.45,10):
        for b in np.linspace(-.45,.45,10): w+=((xx+a-x)**2+(yy+b-y)**2<r*r)/100.
    return (g*w).sum()
def trap(t,p): 
    tc,d,T14,q=p; T23=T14*q; a=abs(t-tc)*2; return -d*np.clip((T14-a)/(T14-T23),0,1)
for tic,evs,F,dur,w in ((253137685,[(11,1607.948),(37,2320.554),(100,4081.110),(101,4123.030)],Tflux(14.368,1.9945),4.5/24,.35),(401319657,[(64,3050.029)],Tflux(14.136,1.433),7/24,.8),(324851034,[(103,4157.2135)],Tflux(14.242,1.714),11/24,1.0)):
    for s,t0 in evs:
        for r in (1.2,1.8):
            t,f,b=phot(tic,s,r,bin_min=10 if s>26 else 30,useq=False); m=abs(t-t0)<w; tt=t[m]-t0; y=f[m]/F/apfrac(tic,s,r); sg=np.std(np.diff(y))/2**.5
            A=np.c_[np.ones(len(tt)),tt,tt**2]
            def res(p): z=y-trap(tt,p); c=np.linalg.lstsq(A,z,rcond=None)[0]; return (z-A@c)/sg
            z=np.linalg.lstsq(A,y,rcond=None)[0]; c0=(((y-A@z)/sg)**2).sum()
            best=min((least_squares(res,[0,.03,dur*x,q0],bounds=([-.1,0,dur*.4,0],[.1,.2,dur*2,.98])) for x in (.8,1.1) for q0 in (.3,.7)),key=lambda q:q.cost)
            e=np.sqrt(np.diag(np.linalg.pinv(best.jac.T@best.jac))); p=best.x
            print(tic,'S',s,'r',r,'n',len(tt),'tc %.4f+-%.4f depth %.2f+-%.2f%% T14 %.2f+-%.2f h flat frac %.2f chi2 %.0f vs flat %.0f'%(t0+p[0],e[0],p[1]*100,e[1]*100,p[2]*24,e[2]*24,p[3],2*best.cost,c0))
