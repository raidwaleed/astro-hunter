import numpy as np,os
from astropy.io.fits import Header
from astropy.wcs import WCS
import pandas as pd,warnings;warnings.filterwarnings('ignore')
import sys; sys.path.insert(0,'/home/user/astro-hunter/swarm_wow_2026_12'); from tools import *
ra,dec=89.854274,-43.511947
q=gaia(f"select source_id,ra,dec,phot_rp_mean_mag as rp,phot_g_mean_mag as g,bp_rp from gaiadr4.gaia_source where 1=contains(point(ra,dec),circle({ra},{dec},0.3)) and phot_g_mean_mag<13.2",budget_s=50)
R={}
for s in (5,6,7,32,33):
    if not os.path.exists(f't{s}.npz'): continue
    z=np.load(f't{s}.npz');w=WCS(Header.fromstring(str(z['hdr']),sep='\n'));I=np.nanmedian(z['f'],0);n=I.shape[0];X,Y=w.all_world2pix(q.ra,q.dec,0);yy,xx=np.mgrid[:n,:n]
    for i,(x,y) in enumerate(zip(X,Y)):
        if not(9<x<n-10 and 9<y<n-10): continue
        r=np.hypot(xx-x,yy-y);an=(r>6)&(r<9)
        for a in(1.5,2.5,3.5):
            bg=np.nanpercentile(z['f'][:,an],30,axis=1);R[(s,i,a)]=np.nanmedian(z['f'][:,r<a].sum(1)-bg*(r<a).sum())
T=pd.Series(R).unstack(0);T.index.names=['i','a']
for a in(1.5,2.5,3.5):
    t=T.xs(a,level='a');t=-2.5*np.log10(t);t['rp']=q.rp.reindex(t.index);it=q.index[q.source_id==4803275133590057472][0]
    pred={}
    for s1 in(5,6,7):
      for s2 in(32,33):
        if s1 not in t or s2 not in t: continue
        d=(t[s1]-t[s2])*1e3;c=d.drop(it).dropna();med=c.median();sc=1.48*np.median(abs(c-med));print('ap',a,f'S{s1}-S{s2}','target %.1f mmag'%(d[it]-med),'comp n',len(c),'scatter %.1f'%sc)
print('--- bright comps, same-CCD pairs');
q['G']=q.g
for a in(2.5,3.5):
    t=-2.5*np.log10(T.xs(a,level='a'))
    for s1,s2 in((5,32),(6,33),(7,33)):
        d=(t[s1]-t[s2])*1e3;c=d.drop(it).dropna();c=c[q.g.reindex(c.index)<12.3];print(a,s1,s2,'target %.1f'%(d[it]-c.median()),'comps',sorted((c-c.median()).round(0).tolist()))
