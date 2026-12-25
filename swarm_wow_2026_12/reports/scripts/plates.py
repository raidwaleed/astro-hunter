import pandas as pd,numpy as np,glob,json
from astropy.time import Time
def load(p):
    d=pd.read_csv(p,low_memory=False); 
    for c in ('magcal_magdep','date_jd','limiting_mag_local','magcal_local_rms','aflags'): d[c]=pd.to_numeric(d[c],errors='coerce')
    n0=len(d); d['yr']=2000+(d.date_jd-2451545)/365.25
    det=d[d.magcal_magdep.notna()&d.limiting_mag_local.notna()]
    # deep plates only, star at least 0.5 mag brighter than plate limit at 14.3, photometric scatter small
    q=det[(det.limiting_mag_local>14.8)&(det.magcal_local_rms<0.4)&(det.magcal_magdep<det.limiting_mag_local-0.2)&(det.fwhm_deg.notna())]
    deep=d[(d.limiting_mag_local>14.8)]
    return q,len(deep),deep.magcal_magdep.notna().sum()
def dec(q,cat):
    o={}
    for a in range(1885,1990,10):
        x=q[(q.yr>=a)&(q.yr<a+10)].magcal_magdep-cat
        if len(x)>=4: o[a+5]=(x.median(),1.4826*np.median(abs(x-x.median()))/np.sqrt(len(x))*1.25,len(x))
    return o
def slope(q):
    x=q[q.yr<1956]; y=x.magcal_magdep.values;t=x.yr.values;k=np.ones(len(x),bool)
    if len(x)<15: return np.nan,np.nan,len(x)
    for _ in range(5):
        p=np.polyfit(t[k],y[k],1);r=y-np.polyval(p,t);s=1.4826*np.median(abs(r[k]));k=abs(r)<3.5*s
    return p[0],r[k].std()/np.sqrt(k.sum())/t[k].std(),k.sum()
R={}
for p in sorted(glob.glob('raw/dasch_*.csv')):
    q,nd,ndet=load(p); cat=float(pd.read_csv(p,nrows=1).cat_mag[0]); n=p[10:-4]; s=slope(q); R[n]=dict(slope=s[0],e=s[1],n=int(s[2]),dec=dec(q,cat),cat=cat,deep=nd,det=int(ndet))
t=R.pop('target'); print('target slope mag/yr',round(t['slope'],4),'+-',round(t['e'],4),'n',t['n'],'deep plates',t['deep'],'detected',t['det'],'cat',t['cat'])
print({k:(round(t['cat']+v[0],2),round(v[1],2),v[2]) for k,v in t['dec'].items()})
sl=np.array([r['slope'] for r in R.values() if np.isfinite(r['slope'])]); print('comparisons',len(sl),'median',np.median(sl).round(4),'sigma',(1.4826*np.median(abs(sl-np.median(sl)))).round(4),'max',sl.max().round(4),'min',sl.min().round(4))
C={}
for a in t['dec']:
    x=np.array([r['dec'][a][0] for r in R.values() if a in r['dec']]); 
    if len(x)>4: C[a]=(np.median(x),np.percentile(x,16),np.percentile(x,84),len(x))
print('comparison offset from catalogue mag by decade',{k:tuple(np.round(v,2)) for k,v in C.items()})
q,_,_=load('raw/dasch_target.csv')
for s,g in q[q.yr<1956].groupby('series'):
    if len(g)>12: print('series',s,len(g),'slope %.4f +- %.4f'%slope(g)[:2],'yrs',round(g.yr.min()),round(g.yr.max()))
json.dump(dict(t={k:[float(z) for z in v] for k,v in t['dec'].items()},C={k:[float(z) for z in v] for k,v in C.items()},cat=t['cat']),open('out/plates.json','w'))
