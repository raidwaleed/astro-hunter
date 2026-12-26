import sys,numpy as np,measure as M
from lc import load_star
t0=int(sys.argv[1]);P,T0,D=map(float,sys.argv[2:5]);W=float(sys.argv[5]);nb=int(sys.argv[6])
m,g=load_star(t0,[],'cache');c=M.clean_masked(g,'det',P,T0,D);red=max(1,M.measure(g,P,T0,D)['red'])
t,r,e=(np.concatenate([x[k] for x in c]) for k in(1,2,3));e=e*red;x=M.phase_d(t,P,T0);b=np.linspace(-W,W,nb+1);i=np.digitize(x,b);o=[]
for j in range(1,nb+1):
    q=i==j
    if q.sum()<2:continue
    v,ev=M.wmean(r[q],1/e[q]**2);o.append((x[q].mean(),1+v,ev))
o=np.array(o);o[:,1]/=np.median(o[np.abs(o[:,0])>.85*D,1]);np.savetxt(sys.argv[7],o);print(len(o),'bins err ppm',round(o[:,2].mean()*1e6),'red',round(red,2))
