import numpy as np
from rvA import *
from scipy.optimize import curve_fit
def g(x,a,m,s,b,k):return a*np.exp(-.5*((x-m)/s)**2)+b+k*(x-m)
E=load('spec/full-spec-109074-60621-63050395805859940.fits')+load('spec/full-spec-109074-60622-63050395805859940.fits')
for w0 in [4047.7,4359.6,5200.5,5462.3,5578.89,5891.6,6302.05,6365.5,6865.7,7318.3,7915.9,8401.5,8888.3]:
    r=[]
    for e in E:
        w,s=e[1],e[4];m=abs(w-w0)<14
        try:
            p,_=curve_fit(g,w[m],s[m],[s[m].max()-np.median(s[m]),w[m][np.argmax(s[m])],1.2,np.median(s[m]),0]);r.append((p[1]-w0)/w0*c)
        except Exception as x:r.append(np.nan)
    print(w0,np.round(r,1),'night diff',round(np.mean(r[2:])-np.mean(r[:2]),1))
# sky continuum cross-correlation in blue (zodiacal/twilight Fraunhofer)
for a,b in[(3700,4000),(3850,4200),(4200,4500),(4700,5000),(5100,5500)]:
    m=(E[0][1]>a)&(E[0][1]<b);A=sum(e[4] for e in E[:2])[m];B=sum(e[4] for e in E[2:])[m]
    h=lambda z:z/np.convolve(np.pad(z,40,'edge'),np.ones(81)/81,'valid')-1
    A,B=h(A),h(B);L=np.arange(-8,9);cc=[np.corrcoef(A[10:-10],np.roll(B,-l)[10:-10])[0,1] for l in L];i=int(np.argmax(cc));
    d=0 if i in(0,16) else .5*(cc[i-1]-cc[i+1])/(cc[i-1]-2*cc[i]+cc[i+1]);print('sky cc',a,b,'shift km/s',round((L[i]+d)*69,1),'peak',round(max(cc),2))
