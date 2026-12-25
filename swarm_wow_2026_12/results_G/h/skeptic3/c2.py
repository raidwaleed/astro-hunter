import sys
from ph import *
import requests,io,os
from numpy.linalg import lstsq
# C: tidal model with Gaia orbit fixed; amplitude + prediction, and comparison stars on same CCD
P=141.94208616;c=2315.3331;ecc=.7902;om=np.radians(27.2)
def kep(t,t0):
    M=2*np.pi*(t-t0)/P;E=M+0.
    for _ in range(60): E=E-(E-ecc*np.sin(E)-M)/(1-ecc*np.cos(E))
    return 2*np.arctan(np.sqrt((1+ecc)/(1-ecc))*np.tan(E/2)),1-ecc*np.cos(E)
M1,R1=1.13,4.42; m2=.62
for M1,R1 in ((1.13,4.42),(1.46,4.17)):
    a=((M1+m2)*(P/365.25)**2)**(1/3)*215.03; q=m2/M1; eps=q*(R1/(a*(1-ecc)))**3; g,u=.45,.6  # K giant TESS band beta~.4,u~.55
    tau=.15*(15+u)*(1+g)/(3-u)
    print('a=%.1f Rsun peri=%.1f Rsun eps=%.0f ppm'%(a,a*(1-ecc),eps*1e6),end=' ')
    tt=np.linspace(-4,4,2000)+c; nu,r=kep(tt,c); si2=np.sin(np.radians(71.5))**2
    # ellipsoidal: dF = eps_r * tau * [ 2 cos^2... ] KOI-54 form: Z2,0 & Z2,2
    er=q*(R1/(a*r))**3; X=np.sin(np.radians(71.5))*np.sin(nu+om)   # projection along line of sight
    f=-tau*2/ (3/2)*er*(1.5*X**2-.5)*1.5/1.5; f=-(4/3)*tau*er*(1.5*X**2-.5)/1.0*.75*1.0
    print('tau %.2f  model pulse min..max %.0f..%.0f ppm (peak at %.2f d)'%(tau,f.min()*1e6,f.max()*1e6,tt[f.argmax()]-c))
t,F,x,y,h=load('cut/C_37.fits',190.24826,-31.73811)
for r in (2,3.5,5):
    f=phot(F,x,y,r)[0];tb,fb,_=binn(t,f/np.median(f),1/24); g=(tb>2309.5)&(tb<2319.2); tt,yy=tb[g],fb[g]
    best=[]
    for off in np.arange(-3.5,3.6,.05):
        nu,rr=kep(tt,c+off); X=(tt-c)/5; B=np.c_[np.ones_like(X),X,X**2,1/rr**3,np.cos(2*nu)/rr**3,np.sin(2*nu)/rr**3]; co=lstsq(B,yy,rcond=None)[0]; best.append((((yy-B@co)**2).sum(),off,co))
    base=((yy-np.c_[np.ones_like(X),X,X**2]@lstsq(np.c_[np.ones_like(X),X,X**2],yy,rcond=None)[0])**2).sum()
    b=min(best,key=lambda z:z[0]); s0=min(best,key=lambda z:abs(z[1])); print('r',r,'n',len(tt),'explained at Gaia time %.3f, best offset %.2f d explained %.3f'%(1-s0[0]/base,b[1],1-b[0]/base)); nu,rr=kep(tt,c+b[1]);pu=np.c_[1/rr**3,np.cos(2*nu)/rr**3,np.sin(2*nu)/rr**3]@b[2][3:]; print('   pulse pk-pk %.0f ppm; omega_light %.0f'%(np.ptp(pu)*1e6,np.degrees(.5*np.arctan2(-b[2][5],b[2][4]))%180))
