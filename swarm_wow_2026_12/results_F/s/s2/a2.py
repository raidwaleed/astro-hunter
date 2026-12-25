from d import *
import sys
def prep(d,off=5):
    d=d.copy();d['yr']=1900+(d.date_jd-2415020.5)/365.25
    ok=d.magcal_magdep.notna()&(d.magcal_magdep<30)
    g=d[ok].copy(); g['m']=g.magcal_magdep; g['depth']=g.limiting_mag_local-g.m; g['af']=g.aflags.fillna(0).astype('int64'); g['bf']=g.bflags.fillna(0).astype('int64')
    return d,g
def slope(g,nb=2000):
    g=g[np.isfinite(g.m)]
    if len(g)<8:return np.nan,np.nan,len(g)
    x=g.yr.values;y=g.m.values
    k=abs(y-np.median(y))<1.5;x=x[k];y=y[k]
    from scipy.stats import theilslopes
    s=theilslopes(y,x)[0];r=y-s*x;q=abs(r-np.median(r))<3.5*1.483*np.median(abs(r-np.median(r)));p=np.polyfit(x[q],y[q],1)
    rng=np.random.default_rng(0);yrs=np.floor(x[q]);u=np.unique(yrs);b=[]
    gx={v:np.where(yrs==v)[0] for v in u}
    for _ in range(200):
        i=np.concatenate([gx[v] for v in rng.choice(u,len(u))])
        if np.ptp(x[q][i])>5:b.append(np.polyfit(x[q][i],y[q][i],1)[0])
    return p[0],np.std(b),q.sum()
if __name__=='__main__':
  import glob
  for f in sorted(glob.glob('sdB_*.csv')+glob.glob('K216_*2.csv')+glob.glob('K216_*5.csv')+glob.glob('K216_*8.csv')+glob.glob('I08*.csv')):
    d,g=prep(pd.read_csv(f,low_memory=False))
    if len(g)<20: continue
    bad=(g.af&(1<<7|1<<25|1<<8|1<<11))>0 # blends/defect roughly
    print('\n##',f,len(d),len(g));print('blend-ish',bad.mean(),'rej',(g.reject_flag!=0).mean())
    from collections import Counter
    c=Counter(b for v in g.af for b in range(31) if v>>b&1);print('aflags bits',dict(c))
    for nm,h in [('all',g),('depth>0.5',g[g.depth>.5]),('depth>1',g[g.depth>1]),('depth>1.5',g[g.depth>1.5]),('lim>15',g[g.limiting_mag_local>15]),('lim>15.5',g[g.limiting_mag_local>15.5])]:
        print(nm,'%.4f+-%.4f n=%d'%slope(h),'med<1910 %.2f 1910-30 %.2f 30-53 %.2f >1965 %.2f'%tuple(h.m[(h.yr>=a)&(h.yr<b)].median() for a,b in [(0,1910),(1910,1930),(1930,1955),(1965,2000)]))
    h=g[g.limiting_mag_local>14.8]
    for s,q in h.groupby('series'):
        if len(q)>7: print(s,'%.4f+-%.4f n=%d'%slope(q),'%.0f-%.0f'%(q.yr.min(),q.yr.max()),'med %.2f'%q.m.median(),'lim',round(q.limiting_mag_local.median(),1))
    # plates where star should be seen
    d['det']=d.magcal_magdep.notna()
    for lo in (14.5,15,15.5): 
        z=d[d.limiting_mag_local>lo]; print('lim>',lo,z.groupby((z.yr//10*10)).det.agg(['mean','size']).round(2).T.to_string())
