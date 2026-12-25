import os
os.environ['OPENBLAS_NUM_THREADS']='1'
import numpy as np,pandas as pd,pickle
from kep import E,night
from scipy.optimize import least_squares
src=open('astfit.py').read().split('for u,sid,P0')[0];exec(src)
u='G17536660598405';A=load(120581932685904128);t,x,s,a,pf=A.T;s=np.sqrt(s**2-.06**2+.035**2)
tv,v,sv=night(u);tv=tv-1/3.;sv=np.hypot(sv,.6)
AU=1.495978707e8
def model(p,t,a,pf,tv):
    P,ec,T0,w,i,Om,a1,al,plx,gam=p[:10]       # a1 in AU (RV), al=a_phot/a1
    B=p[10:14];T=(t-57936)/365.25
    z=E(2*np.pi*(t-T0)/P,ec);X=np.cos(z)-ec;Y=np.sqrt(1-ec**2)*np.sin(z);a0=a1*al*plx
    cw,sw,cO,sO,ci=np.cos(w),np.sin(w),np.cos(Om),np.sin(Om),np.cos(i)
    A_=a0*(cw*cO-sw*sO*ci);B_=a0*(cw*sO+sw*cO*ci);F=a0*(-sw*cO-cw*sO*ci);G=a0*(-sw*sO+cw*cO*ci)
    xx=(B[0]+B[2]*T+B_*X+G*Y)*np.sin(a)+(B[1]+B[3]*T+A_*X+F*Y)*np.cos(a)+plx*pf
    zv=E(2*np.pi*(tv-T0)/P,ec);nu=2*np.arctan2(np.sqrt(1+ec)*np.sin(zv/2),np.sqrt(1-ec)*np.cos(zv/2))
    K=2*np.pi*a1*AU*np.sin(i)/(P*86400*np.sqrt(1-ec**2))
    return xx,gam+K*(np.cos(nu+w)+ec*cw),K
def fit(x,v,p0s,tt=(t,a,pf,s,tv,sv)):
    t,a,pf,s,tv,sv=tt;best=None
    f=lambda p:(lambda m:np.r_[(m[0]-x)/s,(m[1]-v)/sv])(model(p,t,a,pf,tv))
    lo=[120,0,57000,-20,0.05,-20,.05,-3,.3,-200]+[-1e3]*4;hi=[140,.7,59500,20,3.09,20,2,3,4,100]+[1e3]*4
    for p0 in p0s:
        try:r=least_squares(f,p0,bounds=(lo,hi),x_scale=[.05,.02,3,.2,.1,.1,.02,.05,.03,.5,.05,.05,.05,.05],max_nfev=400)
        except Exception as e:continue
        if best is None or r.cost<best.cost:best=r
    return best
W=1/s;T=(t-57936)/365.25;M=np.c_[np.sin(a),np.cos(a),T*np.sin(a),T*np.cos(a),pf];c=np.linalg.lstsq(M*W[:,None],x*W,rcond=None)[0]
p0s=[[129.76,e0,58000+k*32.4,w,i,O,.38,1,1.25,-57,*c[:4]] for e0 in(.1,) for k in range(4) for w in(0,1.57,3.14,4.71) for i in(.87,2.27) for O in(0,1.6,3.1,4.7)]
b=fit(x,v,p0s);p=b.x;xx,vv,K=model(p,t,a,pf,tv);print('cost*2',2*b.cost,'n',len(x)+len(v),'ast chi2',np.sum(((x-xx)/s)**2),len(x),'rv chi2',np.sum(((v-vv)/sv)**2),len(v),'ast rms',np.std(x-xx),'rv rms',np.std(v-vv))
C=np.linalg.pinv(b.jac.T@b.jac);n='P e T0 w i Om a1AU alpha plx gam'.split();er=np.sqrt(np.diag(C))
for k,q,e in zip(n,p,er):print(k,round(q,4),'+-',round(e,4))
print('K',K,'i deg',np.degrees(p[4]))
rng=np.random.default_rng(3);S=rng.multivariate_normal(p,C,4000);am=S[:,6]**3/(S[:,0]/365.25)**2
def m2(am,m1):
    y=np.geomspace(.1,20,3000);return np.interp(am,y**3/(y+m1)**2,y)
print('astrometric+RV mass function M2^3/(M1+M2)^2',np.median(am),am.std())
for m1 in(.8,1.0,1.2,1.5,2,2.5,3):q=m2(am,m1);print('M1',m1,'M2 %.2f +- %.2f'%(np.median(q),q.std()))
pd.DataFrame(dict(tv=tv,v=v,sv=sv,model=vv)).to_csv('lead1_rv.csv',index=False);pd.DataFrame(dict(t=t,al=x,s=s,psi=a,pf=pf,model=xx)).to_csv('lead1_ast.csv',index=False)
# null: random transit residual shuffles: does any period in 20-1200 d come close?
r0=x-M@c
ch=[]
for j in range(40):
    y=M@c+rng.permutation(r0);best=1e9
    for P in np.exp(np.linspace(np.log(20),np.log(1200),1500)):
        ph=2*np.pi*t/P;MM=np.c_[M,np.cos(ph)*np.sin(a),np.sin(ph)*np.sin(a),np.cos(ph)*np.cos(a),np.sin(ph)*np.cos(a)]
        q=np.linalg.lstsq(MM*W[:,None],y*W,rcond=None)[0];best=min(best,np.sum(((y-MM@q)*W)**2))
    ch.append(best)
print('null (residuals shuffled between transits) best chi2 min/median',min(ch),np.median(ch),'vs real',np.sum(((x-xx)/s)**2))
