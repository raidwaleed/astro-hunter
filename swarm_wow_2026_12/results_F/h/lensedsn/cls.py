import pandas as pd,numpy as np,sys
from astropy.cosmology import FlatLambdaCDM
C=FlatLambdaCDM(70,.3);l=pd.read_csv('lenses.csv',low_memory=False)
def zf(s):
    import re
    for m in re.findall(r'\d+\.\d+',str(s)): 
        if 0<float(m)<3: return float(m)
    return np.nan
def run(k):
    x=pd.read_csv(f'xm_{k}.csv').drop_duplicates('oid').set_index('oid');R=[]
    z=pd.read_csv(k+'_ztf.csv').rename(columns={'magpsf':'m'});z['pos']=z.isdiffpos==1
    zi=x[x.zoid.notna()].set_index('zoid')
    s=pd.read_csv(k+'_lsst.csv');s['m']=31.4-2.5*np.log10(s.psfflux.abs());s['pos']=s.psfflux>0;s['fid']=s.band;s['distnr']=np.nan
    s=s[s.snr>5]
    for d,sv in ((z,0),(s,1)):
        for o,g in d.groupby('oid'):
            r=zi.loc[o] if sv==0 else x.loc[o]
            p=g[g.pos];n=p.mjd.round().nunique()
            if n<4: continue
            t=np.sort(p.mjd.values)
            # shortest window holding 90 pct of positive detections
            w=int(np.ceil(.9*len(t)));win=(t[w-1:]-t[:len(t)-w+1]).min()
            L=l.loc[r.lid];pk=p.m.min();zz=zf(L.z)
            ra0=np.average(p.ra,weights=10**(-.4*p.m));de0=np.average(p.dec,weights=10**(-.4*p.m))
            sep=np.hypot((ra0-L.ra)*np.cos(np.radians(L.dec)),de0-L.dec)*3600
            R.append(dict(oid=o,sv=sv,n=len(p),nn=n,neg=int((~g.pos).sum()),win=round(win,1),span=round(t[-1]-t[0]),t0=round(t[0]),pk=round(pk,2),sep=round(sep,1),dnr=round(p.distnr.median(),1),z=zz,M=round(pk-C.distmod(zz).value,2) if zz==zz else np.nan,lens=str(L['name'])[:24],typ=L.typ,grade=L.grade,ref=str(L.ref)[:28],ra=round(ra0,5),dec=round(de0,5)))
    R=pd.DataFrame(R);R.to_csv(f'cls_{k}.csv',index=False)
    print(k,'>=4 nights',len(R),R.sv.value_counts().to_dict())
    c=R[(R.win<200)&(R.neg<=.15*R.n)&(R.win>4)];print('transient-like',len(c),c.sv.value_counts().to_dict());return c
pd.set_option('display.width',300,'display.max_rows',500,'display.max_columns',40)
c=run('real');c.to_csv('cand_real.csv',index=False);print(c.sort_values('t0').to_string(index=False))
c=run('null');print(c.to_string(index=False))
