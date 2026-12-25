import sys;import matplotlib;matplotlib.use('Agg');import matplotlib.pyplot as plt
from phot import *
nm,s,a0,a1,lo,hi=sys.argv[1],sys.argv[2],*map(float,sys.argv[3:7])
t,g,c,pos,med,(x,y)=lcs(f'cubes/{nm}_s{s}.npz');tj=t-1000
fig,ax=plt.subplots(3,1,figsize=(15,14),sharex=True)
b=lambda v:pd.Series(v).groupby(np.floor(tj*8)/8).median()
ax[0].plot(tj,g,'.',ms=3,alpha=.4);B=b(g);ax[0].plot(B.index+1/16,B,'k.-');ax[0].set_ylim(lo,hi);ax[0].grid()
ax[0].set_title(nm+' s'+s+f' x={x:.2f} y={y:.2f}')
z=np.load(f'cubes/{nm}_s{s}.npz');f=z['f'];R=np.hypot(*(np.mgrid[:21,:21]-np.array([y,x])[:,None,None]))
ax[2].plot(tj,np.nanmedian(f[:,R>4],axis=1),'r',lw=.8);ax[2].set_ylabel('bkg');ax[2].set_yscale('symlog')
for i,(k,p) in enumerate(zip(c,pos)): 
    B=b(k);ax[1].plot(B.index+1/16,B-B[(B.index>a0)&(B.index<a0+2)].median()+i*4*0,lw=.8,label=f'{p[0]},{p[1]} {p[2]:.0f}')
ax[1].set_ylim(lo,hi);ax[1].legend(ncol=9,fontsize=6);ax[1].grid();ax[0].set_xlim(a0,a1)
plt.tight_layout();plt.savefig('zoom.png',dpi=65)
