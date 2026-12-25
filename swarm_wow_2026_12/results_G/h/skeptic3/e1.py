from ph import *
R=(225.8725159,68.5482522)
import pandas as pd
D=[1722.70,2431.78,2605.63,3380.49]
# halo host position: TIC 233190203; neighbour = 1693818007850160896 at centre. from hunter neighbour is E6.6 N-11.6 of the halo star
import matplotlib;matplotlib.use('Agg');import matplotlib.pyplot as plt
fig,ax=plt.subplots(4,2,figsize=(14,14))
for i,(s,c) in enumerate(zip((15,41,47,76),D)):
    t,F,x,y,h=load(f'cut/E_{s}.fits',*R)
    w=WCS(h[2].header); dec=R[1]+11.6/3600;ra=R[0]-6.6/3600/np.cos(np.radians(dec)); hx,hy=w.all_world2pix(ra,dec,0)
    f,bg,*_=phot(F,(x+hx)/2,(y+hy)/2,1.6); g=abs(t-c)<1.5; tb,fb,_=binn(t[g],f[g]/np.median(f[g]),1/24/2)
    on=abs(t-c)<.06; o=(abs(t-c)>.35)&(abs(t-c)<.7); d=F[o].mean(0)-F[on].mean(0); d-=np.median(d); Y,X=np.mgrid[:d.shape[0],:d.shape[1]]; m=np.hypot(X-(x+hx)/2,Y-(y+hy)/2)<2.3
    from scipy.special import erf; from scipy.optimize import least_squares
    q=lambda c_,z,sg:.5*(erf((c_+.5-z)/sg/2**.5)-erf((c_-.5-z)/sg/2**.5)); P=lambda p:p[3]*q(X,p[0],p[2])*q(Y,p[1],p[2])+p[4]
    r=least_squares(lambda p:(P(p)-d)[m],[x,y,.7,d.max()*2,0]).x
    J=np.array([np.array(w.all_world2pix(R[0]+1/3600/np.cos(np.radians(R[1])),R[1],0))-[x,y],np.array(w.all_world2pix(R[0],R[1]+1/3600,0))-[x,y]]).T
    e=np.linalg.inv(J)@(np.array(r[:2])-[x,y]); print(s,'bg ratio',np.round(bg[on].mean()/bg[o].mean(),3),'dip centre rel. to neighbour EB: E %.1f N %.1f arcsec (dist %.1f); halo star at E-6.6 N+11.6 (dist %.1f)'%(*e,np.hypot(*e),np.hypot(e[0]+6.6,e[1]-11.6)),'lost flux %.1f e/s'%r[3],'of combined %.0f'%np.median(f))
    ax[i,0].plot(tb,fb,'k.');ax[i,0].set_title(s);ax[i,1].imshow(d,origin='lower');ax[i,1].plot(x,y,'r+',ms=12);ax[i,1].plot(hx,hy,'wx',ms=12)
plt.savefig('e1.png',dpi=50)
z=np.load('ep_E.npz');t,m=z['t'],z['m'];k=np.isfinite(m);t,m=t[k],m[k];o=np.argsort(-m)[:8];print('Gaia faint epochs BTJD(TCB~)',[(round(t[j]-2457000,3),round(m[j]-np.median(m),3)) for j in o])
tt=np.array(D);print('TESS intervals',np.diff(tt))
faint=t[m-np.median(m)>.08]-2457000
# search P explaining 4 TESS dips + Gaia faint
full=np.concatenate([tt,faint]);best=[]
for P in np.exp(np.arange(np.log(3),np.log(200),2e-6)):
    ph=np.abs((full-tt[0]+P/2)%P-P/2); 
    if ph.max()<.12: best.append((P,ph.max()))
print(len(faint),'faint; periods matching all',len(best),best[:3],best[-8:])
