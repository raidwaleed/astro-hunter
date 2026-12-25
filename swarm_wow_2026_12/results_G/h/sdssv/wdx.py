import pandas as pd,numpy as np
from astropy.table import Table
a=Table.read('dl/vac/DA_DWD_DR19-1.0.1.fits',hdu=1).to_pandas(); b=Table.read('dl/vac/DA_DWD_DR19-1.0.1.fits',hdu=2).to_pandas()
print(a.eta.describe(percentiles=[.5,.9,.98,.99])); a=a.sort_values('eta',ascending=False).reset_index(drop=True); a['rank']=a.index+1
c=pd.read_csv('wd_cands.csv').set_index('sdss_id')
for i,r in c.iterrows():
    q=a[(a.sdss_id==i)|(a.gaia_dr3_id==r.gaia_dr3_source_id)]; e=b[(b.sdss_id==i)|(b.gaia_dr3_id==r.gaia_dr3_source_id)]
    print(i,int(r.n),round(r.dv),round(r.g_mag,2),'VAC eta/rank',q[['eta','rank']].round(2).values.tolist(),'nexp',len(e))
b.to_pickle('dwd_exp.pkl')
def ls(t,v,e,fmin,fmax,os=8):
    w=1/e**2; T=t.max()-t.min(); f=np.arange(fmin,fmax,1/T/os); best=np.empty(len(f)); 
    for k in range(0,len(f),4000):
        ph=2*np.pi*f[k:k+4000,None]*(t-t[0]); A=np.stack([np.ones_like(ph),np.cos(ph),np.sin(ph)],-1); M=np.einsum('fti,t,ftj->fij',A,w,A); y=np.einsum('fti,t,t->fi',A,w,v); x=np.linalg.solve(M,y[...,None])[...,0]; best[k:k+4000]=((v-np.einsum('fti,fi->ft',A,x))**2*w).sum(1)
    o=np.argsort(best); out=[]
    for j in o:
        if all(abs(f[j]-g)>2/T for g,_ in out): out.append((f[j],best[j]))
        if len(out)>=5: break
    return out
vis=pd.read_pickle('wd_visits.pkl')
for i in [60477185,58640185,55764036,57008599,80025249,62245378,78780631]:
    e=b[b.sdss_id==i]; e=e[e.eRV<60]
    v=vis[vis.sdss_id==i]
    src='exp' if len(e)>=8 else 'visit'
    if src=='exp': t,y,s=e.TAI.values.astype(float),e.RV.values.astype(float),np.hypot(e.eRV.values,8); t=t/86400 if t.max()>1e6 else t
    else: t,y,s=v.tai_beg.values/86400,v.v.values,v.s.values
    try: o=ls(t,y,s,.05,15 if src=='exp' else 5,5 if t.max()-t.min()>400 else 8); print(i,src,len(t),'T',round(t.max()-t.min()),[(round(1/f,5),round(c,1)) for f,c in o],'const chi2',round((((y-np.average(y,weights=1/s**2))/s)**2).sum(),0))
    except Exception as x: print(i,repr(x))
