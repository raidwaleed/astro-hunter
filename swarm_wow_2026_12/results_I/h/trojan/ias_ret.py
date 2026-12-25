from clones import *; import sys
from unw import *
for name,res in (('A/2019 G3','6/-1'),('2021 XZ3','9/-2')):
    p,q=map(int,res.split('/-')); ep,S,_=clones(name,8,seed=11); out=[]
    for sg in (-1,1):
        sim,sun=base(ep); o,w=run([s+sun for s in S],sim,sg*4000,160); out.append(o)
    X=np.concatenate([out[0][::-1],out[1][1:]]); nn=160; cb,Mb=bary(X); H=elems(X,X[:,[0]],MSUN); B=elems(X,cb[:,None],Mb)
    for j in range(5,13):
        ph=angles(X,j,15,1,p,q,H,B)[0]; l,r=nowin(ph,nn,np.radians(330)); print(name,'IAS15 clone',j-5,'lib',(l-nn)*25,(r-nn)*25,'half-span',round(np.degrees(np.ptp(np.unwrap(ph[l:r+1])))/2),'cycles',cycles(ph,l,r)/2,'a',round(np.median(B[0][:,j]),3),flush=True)
