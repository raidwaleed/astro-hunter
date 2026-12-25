import sys,numpy as np
from ana import load,lib
f,q,p,m,c=sys.argv[1],*map(int,sys.argv[2:6]);c=np.radians(c)
z=[]
for sg in(1,-1):
    (a,e,i,Om,w,M),lj=load(f,sg);T,u=lib(q*M-p*lj+p*Om+m*w,c);k=int(np.median(T)/5)
    x=np.convolve(u[:k,0],np.ones(21)/21,'same');s=np.sign(x);nc=(s[1:]*s[:-1]<0).sum()
    print('F' if sg>0 else 'B','T',np.median(T),'range',T.min(),T.max(),'zero crossings',nc,'mean a',np.nanmean(a[:k,0]).round(4),'a range',np.nanmin(a[:k,0]).round(3),np.nanmax(a[:k,0]).round(3),'a_res',round(5.2026*(q/p)**(2/3),3),'mean phi',np.degrees(u[:k,0].mean()).round(0),'amp',np.degrees(np.abs(u[:k,0]).max()).round(0),'i',np.degrees([i[:k,0].min(),i[:k,0].max()]).round(0),'e',e[:k,0].min().round(2),e[:k,0].max().round(2))
