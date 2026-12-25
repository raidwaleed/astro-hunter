import sys;import matplotlib;matplotlib.use('Agg');import matplotlib.pyplot as plt
from phot import *
nm,s,r0,r1,a0,a1=sys.argv[1],sys.argv[2],*map(float,sys.argv[3:7]);wins=[tuple(map(float,w.split(','))) for w in sys.argv[7:]]
z=np.load(f'cubes/{nm}_s{s}.npz');t=z['t']-1000;f=z['f'].astype(float);x,y=float(z['x']),float(z['y'])
f=np.nan_to_num(f)
ref=np.median(f[(t>r0)&(t<r1)],axis=0);d=f-ref;yy,xx=np.mgrid[:21,:21];R=np.hypot(xx-x,yy-y)
cont=np.zeros_like(R,bool)
faint=ref<np.percentile(ref,60)
P=np.exp(-R**2/2/0.85**2)
def bg(mask):
    A=np.c_[np.ones(mask.sum()),xx[mask]-x,yy[mask]-y];c=np.linalg.lstsq(A,d[:,mask].T,rcond=None)[0];return d-(c[0][:,None,None]+c[1][:,None,None]*(xx-x)+c[2][:,None,None]*(yy-y))
D1=bg((R>3.5)&(R<8)&faint);D2=bg((R>3)&(R<5.5));
def psf(D,rad=2.0):
    m=R<rad;return (D[:,m]*P[m]).sum(1)/(P[m]**2).sum()*P.sum()
L={'ap3 far':D1[:,(abs(xx-round(x))<=1)&(abs(yy-round(y))<=1)].sum(1),'ap2 near':D2[:,R<1.5].sum(1),'psf far':psf(D1),'psf near':psf(D2)}
# PCA of other pixels, trained on pre-window only
pre=(t>r0)&(t<r1);O=D1[:,(R>4)];O=O-O[pre].mean(0);U,S,V=np.linalg.svd(O,full_matrices=False);X=np.c_[np.ones(len(t)),U[:,:4]]
g=L['psf far'];L['psf-pca4(pre fit)']=g-X@np.linalg.lstsq(X[pre],g[pre],rcond=None)[0]
fig=plt.figure(figsize=(17,17));a=fig.add_subplot(2,1,1);out={'btjd':t+1000}
for i,(k,v) in enumerate(L.items()):
    out[k]=v;b=pd.Series(v).groupby(np.floor(t*8)/8).median();a.plot(b.index+1/16,b+i*8,'.-',label=k+f' +{i*8}');a.axhline(i*8,c='0.8',lw=.5)
a.set_xlim(a0,a1);w=(t>a0)&(t<a1);a.set_ylim(-5,np.percentile(L['psf far'][w],99)+38);a.legend();a.grid(axis='x')
for i,(p,q) in enumerate(wins):
    m=(t>p)&(t<q);im=np.median(D1[m],axis=0);b=fig.add_subplot(2,len(wins),len(wins)+1+i);b.imshow(im,origin='lower',vmin=-1.5,vmax=3);b.plot(x,y,'r+');b.set_title(f'{p}-{q} n={m.sum()}')
plt.tight_layout();plt.savefig('det.png',dpi=60);pd.DataFrame(out).to_csv(f'lc_{nm}_s{s}.csv',index=False)
