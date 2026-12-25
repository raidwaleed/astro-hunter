import sys,numpy as np
from ana import load,lib
# remarkable? fraction of null orbits librating (either centre) >=1000 yr both directions, any m
f,q,p=sys.argv[1],int(sys.argv[2]),int(sys.argv[3])
ok=[]
for sg in (1,-1):
    (a,e,i,Om,w,M),lj=load(f,sg)
    d={}
    for m in range(-p-2 if p%2 else -p-2,p+3,2):
        for c in (0,np.pi): d[m,round(c)]=lib(q*M-p*lj+p*Om+m*w,c)[0]
    ok.append(d)
for y in (1000,3000,5000):
    r={k:float(np.mean((ok[0][k]>=y)&(ok[1][k]>=y))) for k in ok[0]}
    print(y,'yr each way:',{k:round(v,2) for k,v in r.items() if v>0},'any',np.mean(np.any([(ok[0][k]>=y)&(ok[1][k]>=y) for k in ok[0]],0)))
