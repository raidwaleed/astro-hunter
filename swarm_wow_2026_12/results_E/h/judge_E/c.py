import numpy as np
from astropy.io import fits
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
R='/tmp/claude-0/s/854750980278/scratchpad/wow/h/refute_E1/raw/'
def ev(fn,ra,dec,r):
    h=fits.open(R+fn); hd=h[1].header; d=h[1].data; n=[c.lower() for c in h[1].columns.names]
    i=n.index('x')+1; cx=hd[f'TCDLT{i}']
    x=(ra-hd[f'TCRVL{i}'])*np.cos(np.radians(dec))/cx+hd[f'TCRPX{i}']; y=(dec-hd[f'TCRVL{i+1}'])/hd[f'TCDLT{i+1}']+hd[f'TCRPX{i+1}']
    q=np.hypot(d['x']-x,d['y']-y)*abs(cx)*3600; e=(d['energy']>500)&(d['energy']<8000)
    m=(q<r)&e; b=(q>15)&(q<40)&e
    return np.sort(np.array(d['time'][m],float)), np.sort(np.array(d['time'][b],float)), b.sum()*r*r/(40**2-15**2)
def z(t,f,n):
    s=np.zeros(len(f))
    for k in range(1,n+1):
        for i in range(0,len(f),1000): s[i:i+1000]+=abs(np.exp(2j*np.pi*k*np.outer(f[i:i+1000],t-t[0])).sum(1))**2
    return 2*s/len(t)
fig,ax=plt.subplots(2,2,figsize=(12,7))
rng=np.random.default_rng(5)
for a,(o,fn,ra,dec,r,lo,hi) in zip(ax,[('11232','acisf11232N003_evt2.fits.gz',281.2871,-3.0797,8,6.6,2000),('27060','acisf27060N002_evt2.fits.gz',288.7367,10.6108,15,55,75)]):
    t,b,nb=ev(fn,ra,dec,r); T=np.ptp(t); f=np.arange(1/hi,1/lo,.15/T)
    z1=z(t,f,1); j=z1.argmax(); z2=z(t,f,2); k=z2.argmax()
    zb=z(b,f,1); w=abs(f-f[j])<1/T
    print(o,'n',len(t),'bg',round(nb,1),'Z1 %.1f P %.4f; Z2 %.1f P %.4f'%(z1[j],1/f[j],z2[k],1/f[k]),'next indep Z1 %.1f'%z1[abs(f-f[j])>4/T].max(),'bg at P %.1f of %d'%(zb[w].max(),len(b)),'halves',[round(z(q,f[w],1).max(),1) for q in (t[t<t[0]+T/2],t[t>=t[0]+T/2])])
    a[0].plot(1/f,z1,lw=.5); a[0].set_xscale('log'); a[0].set_title(o+' Z2_1'); a[1].step(np.arange(24)/12,np.tile(np.histogram(((t-t[0])*f[j])%1,12)[0],2)); a[1].set_title('fold %.4f'%(1/f[j]))
t,b,nb=ev('acisf11801N003_evt2.fits.gz',281.2871,-3.0797,8); print('11801 n',len(t),'bg',nb)
t,b,nb=ev('acisf26525N002_evt2.fits.gz',288.7367,10.6108,15);T=np.ptp(t);f=np.arange(1/75,1/55,.15/T);q=z(t,f,2);print('26525',len(t),nb,'Z2_2 %.1f P %.3f'%(q.max(),1/f[q.argmax()]))
plt.tight_layout();plt.savefig('chandra.png',dpi=70)
