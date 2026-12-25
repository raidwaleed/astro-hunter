import sys,numpy as np,pandas as pd,search,fetch,matplotlib;matplotlib.use('Agg');import matplotlib.pyplot as plt
from concurrent.futures import ThreadPoolExecutor
tic,s=int(sys.argv[1]),int(sys.argv[2]); T=[float(x) for x in sys.argv[4:]]; 
q=pd.read_csv('allspoc.csv');d=pd.read_csv('tic_bright.csv').set_index('tic')
if tic not in d.index: d=pd.read_csv('tic_bright2.csv').set_index('tic')
c=d[d.index.isin(q[q.sector==s].tic)]; r=np.hypot((c.ra-d.ra[tic])*np.cos(np.radians(d.dec[tic])),c.dec-d.dec[tic]); c=c.assign(r=r).sort_values('r').head(15)
fs=[q[(q.tic==t)&(q.sector==s)].file.iloc[0] for t in c.index]
with ThreadPoolExecutor(5) as ex: list(ex.map(fetch.one,fs))
fig,ax=plt.subplots(8,2,figsize=(20,20));ax=ax.T.ravel()
for a,t,f in zip(ax,c.index,fs):
    z=np.load('lc/'+f.replace('_lc.fits','.npz'));g,(y,ss)=search.grid(z['t'],z['pdc']/np.nanmedian(z['pdc'])-1,z['sap']/np.nanmedian(z['sap'])-1)
    l=np.nanpercentile(abs(y),95)*3; a.plot(g,y*1e6,'k.',ms=3);a.plot(g,ss*1e6-l*1e6,'b.',ms=2);a.set_ylim(-2.5e6*l,1e6*l);[a.axvline(x,color='r',lw=.6) for x in T];m=z['meta'];a.set_title(f"{t} r={c.r[t]:.2f}deg T{m[4]:.1f} cam{m[2]:.0f} ccd{m[3]:.0f} R{c.rad[t]}",fontsize=9)
plt.tight_layout();plt.savefig(sys.argv[3],dpi=50)
