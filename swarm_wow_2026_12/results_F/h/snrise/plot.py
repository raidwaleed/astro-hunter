import glob,sys;import matplotlib;matplotlib.use('Agg');import matplotlib.pyplot as plt
from phot import *
h=pd.read_pickle('hits2.pkl').set_index('name');fs=sys.argv[3].split(",")
a0=sys.argv[1]
fig,ax=plt.subplots(6,3,figsize=(21,24));ax=ax.ravel()
for a,f in zip(ax,fs):
    nm=f.split('/')[1].rsplit('_s',1)[0];t,g,c,pos,med,(x,y)=lcs(f)
    r=h.loc[nm];tj=t-1000
    g6=pd.Series(g).rolling(6,center=True,min_periods=2).median()
    pk=10**(.4*(20.44-r.mag))
    for k in c: a.plot(tj,pd.Series(k).rolling(12,center=True,min_periods=2).median(),c='0.75',lw=.6)
    a.plot(tj,g,'.',ms=2,c='C0',alpha=.4);a.plot(tj,g6,c='k',lw=1)
    a.axvline(r.t0,c='r',ls=':');a.axhline(pk,c='g',ls='--');a.set_ylim(-.35*pk,1.3*pk)
    a.set_title(f'{f[6:-4]} {r.type} m={r.mag:.1f} x={x:.1f},{y:.1f} star={med[int(round(y)),int(round(x))]:.0f}')
plt.tight_layout();plt.savefig(f'pl_{a0}.png',dpi=55)
