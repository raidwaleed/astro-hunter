import json,numpy as np
from math import gcd
from ana import load,lib
nm=json.load(open('census_names.json'));f='census_ias15_4_1.npz'
import glob;f=glob.glob('census_*.npz')[0]
A=[load(f,s) for s in(1,-1)];inc=np.degrees(A[0][0][2][0]);a0=np.nanmedian(A[0][0][0][:200],0)
hit={}
for p in(1,2,3,4):
  for q in range(1,31):
    if gcd(p,q)>1: continue
    ar=5.2026*(q/p)**(2/3);near=np.abs(a0/ar-1)<.04
    if not near.any(): continue
    for m in range(-p-2,p+3,2):
      for c in(0,np.pi):
        R=[lib(q*o[5]-p*l+p*o[3]+m*o[4],c) for o,l in A]
        for j in np.where(near)[0]:
            T=[r[0][j] for r in R]
            if min(T)<1000: continue
            nc=0
            for r,t in zip(R,T): x=np.convolve(r[1][:int(t/5),j],np.ones(11)/11,'same');s=np.sign(x);nc+=(s[1:]*s[:-1]<0).sum()
            if nc>=4: hit.setdefault(j,[]).append((min(T),p,q,m,int(round(c)),int(nc)))
print(len(nm),'objects; librating >=1kyr both ways, >=4 centre crossings:',len(hit),' >=3kyr:',sum(max(h)[0]>=3000 for h in hit.values()),'>=5kyr',sum(max(h)[0]>=5000 for h in hit.values()))
for j,h in sorted(hit.items(),key=lambda t:-max(t[1])[0]): 
    b=max(h);print(nm[j],'a%.2f i%.1f'%(a0[j],inc[j]),'%d/-%d m=%d c=%d T>=%d cross %d'%(b[1],b[2],b[3],180*(b[4]>0),b[0],b[5]))
