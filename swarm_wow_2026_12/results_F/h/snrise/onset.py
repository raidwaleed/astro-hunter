from tf import run
from phot import *
import matplotlib;matplotlib.use('Agg');import matplotlib.pyplot as plt
nm,s='SN2025ztn',97;M=lambda m:m-56999.5-1000  # MJD->BTJD-1000... 
off=2457000-2400000.5+1000   # MJD = tj+off
print('off',off)
wins=dict(foot=(60957.5,60959.05),foot1=(60957.5,60958.3),foot2=(60958.3,60959.05),after=(60959.3,60960.0))
for pre in [(2950.5,2956),(2949.7,2953),(2953,2956.5),(2936.5,2945)]:
  for K,rad,o,sig in [(0,5,1,.8),(0,7,2,.8),(3,7,2,.8),(3,6,2,.65),(6,8,2,1.0)]:
    t,F,chi,_,(x,y),ref,d=run(nm,s,*pre,K=K,rad=rad,order=o,sig=sig);m=t+off
    base=(m>60955)&(m<60957);v=[np.median(F[(m>a)&(m<b)])-np.median(F[base]) for a,b in wins.values()]
    prev=[np.median(F[(m>a-13.7)&(m<b-13.7)])-np.median(F[base+0==1])*0-np.median(F[(m>60955-13.7)&(m<60957-13.7)]) for a,b in wins.values()]
    print(pre,K,rad,o,sig,'SN',np.round(v,2),'prev orbit',np.round(prev,2))
# comps
C=[];P=[]
for cx in range(2,19):
  for cy in range(2,19):
    if np.hypot(cx-x,cy-y)>4.2:
        F=run(nm,s,2950.5,2956,pos=(cx,cy))[1];C.append([np.median(F[(m>a)&(m<b)])-np.median(F[base]) for a,b in wins.values()]);P.append(ref[cy-1:cy+2,cx-1:cx+2].max())
C=np.array(C);P=np.array(P);t,F,*_=run(nm,s,2950.5,2956);v=np.array([np.median(F[(m>a)&(m<b)])-np.median(F[base]) for a,b in wins.values()])
pk=ref[9:12,10:13].max();sel=P<2*pk
print('ref peak near SN',pk,'n comps',len(C),'similar-brightness',sel.sum())
for i,k in enumerate(wins): 
    q=C[:,i];print(k,'SN',round(v[i],2),'comp med/MADstd',round(np.median(q),2),round(1.4826*np.median(abs(q-np.median(q))),2),'n>=SN',(q>=v[i]).sum(),'similar',(q[sel]>=v[i]).sum(), 'positions',P[q>=v[i]][:8])
# free position fit of diff image
yy,xx=np.mgrid[:21,:21];b=(m>60955)&(m<60957)
fig,ax=plt.subplots(1,4,figsize=(18,5))
D=d-np.median(d[b],0)
gs=[('foot',60957.5,60959.05),('after',60959.3,60960),('late',60966,60967),('prev orbit',60957.5-13.7,60959.05-13.7)]
for a,(k,p,q) in zip(ax,gs):
    im=np.median(D[(m>p)&(m<q)],0);im=im-np.median(im);a.imshow(im,origin='lower',vmin=-1.5,vmax=(6 if k=='late' else 1.5));a.plot(x,y,'r+');a.set_title(k)
    best=None
    for cx in np.arange(x-2.5,x+2.6,.25):
        for cy in np.arange(y-2.5,y+2.6,.25):
            PP=np.exp(-.5*((xx-cx)**2+(yy-cy)**2)/.85**2);gy,gx=np.gradient(ref);R=np.hypot(xx-x,yy-y)<5.5
            A=np.c_[PP[R],np.ones(R.sum()),xx[R]-x,yy[R]-y,gx[R]/30,gy[R]/30];c,rs,_,_=np.linalg.lstsq(A,im[R],rcond=None);r=((im[R]-A@c)**2).sum()
            if c[0]>0 and (best is None or r<best[0]):best=(r,cx-x,cy-y,c[0])
    print(k,'best offset px',best)
plt.tight_layout();plt.savefig('onset.png',dpi=55)
