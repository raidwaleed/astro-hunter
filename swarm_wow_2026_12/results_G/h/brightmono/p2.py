import numpy as np,matplotlib;matplotlib.use('Agg');import matplotlib.pyplot as plt,glob,search
fig,ax=plt.subplots(6,1,figsize=(18,20))
import pandas as pd;q=pd.read_csv('allspoc.csv');q=q[q.tic==78382063].sort_values('sector')
for a,f in zip(ax,q.file):
    z=np.load('lc/'+f.replace('_lc.fits','.npz'));a.plot(z['t'],(z['pdc']/np.nanmedian(z['pdc'])-1)*1e6,'k.',ms=2);a.plot(z['t'],(z['sap']/np.nanmedian(z['sap'])-1)*1e6-1500,'b.',ms=2);a.set_ylim(-3500,800);a.set_title(f)
    if '0108' in f or '0109' in f:
        for k in(-2,-1,0,1):a.axvline(4340.91+k*17.82,color='r',lw=.5)
        a.set_xlim(z['t'][0],z['t'][-1])
z=np.load('lc/'+q.file.iloc[-1].replace('_lc.fits','.npz'))
for a,t0 in zip(ax[4:],(4323.09,4340.91)):
    g,(y,s)=search.grid(z['t'],z['pdc']/np.nanmedian(z['pdc'])-1,z['sap']/np.nanmedian(z['sap'])-1);m=abs(g-t0)<1.3;a.plot(g[m],y[m]*1e6,'ko');a.plot(g[m],s[m]*1e6-900,'bo');[a.axvline(x,color='g') for x in z['dump'] if abs(x-t0)<1.3];a.set_title(str(t0))
plt.tight_layout();plt.savefig('p2.png',dpi=55)
