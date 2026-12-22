import sys,numpy as np,measure as M
from lc import load_star
t=int(sys.argv[1]);P0,T0,D=map(float,sys.argv[2:5])
m,g=load_star(t,[],'cache')
for s in g:
    c=M.clean_masked([s],'det',P0,T0,D)
    if not c:continue
    _,x,r,e=c[0][:4];n=np.round((x-T0)/P0);h=x-T0-n*P0;o=[]
    for k in np.unique(n):
        q=(n==k)&(abs(h)<D/2)
        if q.sum()>=2:o.append('%.2f:%.0f(%.1f)'%(T0+k*P0,-1e6*np.average(r[q],weights=1/e[q]**2),-np.average(r[q],weights=1/e[q]**2)*np.sqrt((1/e[q]**2).sum())))
    sd=np.std(r)*1e6;q=np.argsort(np.convolve(r,np.ones(6)/6,'same'))[:1];print('S%d sd %.0f'%(s['sector'],sd),' '.join(o),'| deepest 1 h at %.2f: %.0f ppm'%(x[q[0]],-1e6*np.convolve(r,np.ones(6)/6,'same')[q[0]]))
