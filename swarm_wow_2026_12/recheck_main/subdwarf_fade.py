import sys,io,numpy as np,pandas as pd
sys.path.insert(0,'/home/user/astro-hunter/swarm_wow_2026_12')
import tools
sid=1734533812483812736
def slope(d,b):
    t=pd.to_numeric(d[f'{b}_obs_time'],errors='coerce'); f=pd.to_numeric(d[f'{b}_flux'],errors='coerce')
    ok=t.notna()&f.notna()&(f>0); t=t[ok].values/365.25; m=-2.5*np.log10(f[ok].values)
    if len(t)<12: return None
    k=np.ones(len(t),bool)
    for _ in range(5):
        p=np.polyfit(t[k],m[k],1); r=m-np.polyval(p,t); s=1.4826*np.median(abs(r[k]-np.median(r[k])))
        k=abs(r)<4*max(s,1e-4)
    e=r[k].std()/np.sqrt(k.sum())/t[k].std()
    return p[0]*1e3,e*1e3,k.sum(),r[k].std()*1e3,np.ptp(t)
def rd(ids):
    b=tools.epoch(ids); return pd.read_csv(io.BytesIO(b)) if b else None
d=rd([sid]); 
for b in ('g','bp','rp'): print('target',b,'slope mmag/yr, err, n, rms mmag, yrs:',slope(d,b))
g=d.assign(y=2010+d.g_obs_time/365.25); g['m']=-2.5*np.log10(g.g_flux); print(g.groupby(g.y.astype(int)).m.agg(['median','size']).round(4).T.to_string())
c=tools.gaia("select top 60 source_id,phot_g_mean_mag,bp_rp from gaiadr4.gaia_source where 1=contains(point('ICRS',ra,dec),circle('ICRS',313.25433,4.17639,0.5)) and phot_g_mean_mag between 13.6 and 14.6 order by source_id",budget_s=45)
print('neighbours',len(c)); o=[]
ids=[int(x) for x in c.source_id if int(x)!=sid][:50]
q=rd(ids)
for s,x in q.groupby('source_id'):
    r=slope(x,'g'); 
    if r: o.append(r[0])
o=np.array(o); print('neighbours n',len(o),'median',np.median(o).round(2),'MAD-sigma',(1.4826*np.median(abs(o-np.median(o)))).round(2),'5 largest |slope|',sorted(o,key=abs)[-5:])
