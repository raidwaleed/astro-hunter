import sys,numpy as np,pandas as pd,search,fetch,os
import matplotlib;matplotlib.use('Agg');import matplotlib.pyplot as plt
A=[(int(x.split(':')[0]),int(x.split(':')[1]),float(x.split(':')[2]),float(x.split(':')[3])) for x in sys.argv[2:]]
q=pd.read_csv('allspoc.csv')
fig,ax=plt.subplots(len(A),4,figsize=(20,3.2*len(A)),squeeze=False)
for a,(tic,s,t0,D) in zip(ax,A):
    f=q[(q.tic==tic)&(q.sector==s)].file.iloc[0]; fetch.one(f); z=dict(np.load('lc/'+f.replace('_lc.fits','.npz')))
    g,(y,ys,b)=search.grid(z['t'],z['pdc']/np.nanmedian(z['pdc'])-1,z['sap']/np.nanmedian(z['sap'])-1,z['bkg']/np.nanmedian(z['sap']))
    a[0].plot(g,y*1e6,'k.',ms=2);a[0].plot(g,ys*1e6-np.nanpercentile(abs(y),98)*2e6,'b.',ms=2);a[0].axvline(t0,color='r',lw=.5);a[0].set_title(f'TIC {tic} S{s} pdc / sap')
    m=abs(z['t']-t0)<max(1.2,2.5*D/24)
    a[1].plot(z['t'][m],(z['pdc']/np.nanmedian(z['pdc'])-1)[m]*1e6,'.',c='.7',ms=3);mm=abs(g-t0)<max(1.2,2.5*D/24);a[1].plot(g[mm],y[mm]*1e6,'ko',ms=4);a[1].set_title('pdc')
    a[2].plot(z['t'][m],(z['sap']/np.nanmedian(z['sap'])-1)[m]*1e6,'.',c='.7',ms=3);a[2].plot(g[mm],ys[mm]*1e6,'bo',ms=4);a[2].set_title('sap')
    for x in z['dump']:
        if abs(x-t0)<1.2:[p.axvline(x,color='g',lw=.4) for p in a[1:3]]
    r=(z['mx']-z['px'])[m];a[3].plot(z['t'][m],(r-np.nanmedian(r))*1e3,'m.',ms=3);r=(z['my']-z['py'])[m];a[3].plot(z['t'][m],(r-np.nanmedian(r))*1e3+4,'c.',ms=3);a[3].plot(g[mm],(b[mm]-np.nanmedian(b[mm]))*1e3-4,'y.');a[3].set_title('centroids (mpix), bkg (1e-3)')
plt.tight_layout();plt.savefig(sys.argv[1],dpi=60)
