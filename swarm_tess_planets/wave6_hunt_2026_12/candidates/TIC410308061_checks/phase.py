import numpy as np,measure as M
from lc import load_star
P,T0,D=0.8921262,0.0532612642,0.0399
m,g=load_star(410308061,[],'cache_f');c=M.clean_masked(g,'det',P,T0,D);red=M.measure(g,P,T0,D)['red']
t,r,e=(np.concatenate([x[k] for x in c]) for k in(1,2,3));e=e*red
x=M.phase_d(t,P,T0);b=np.linspace(-.12,.12,49);i=np.digitize(x,b);o=[]
for j in range(1,49):
    q=i==j;v,ev=M.wmean(r[q],1/e[q]**2);o.append((x[q].mean(),1+v,ev))
o=np.array(o);base=np.median(o[np.abs(o[:,0])>.03,1]);o[:,1]/=base;np.savetxt('phase410.txt',o);print(len(o),o[:,2].mean()*1e6)
