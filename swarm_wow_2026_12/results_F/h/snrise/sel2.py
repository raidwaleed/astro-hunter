import pandas as pd,numpy as np,re,requests,json
from concurrent.futures import ThreadPoolExecutor
from astropy.time import Time
from astropy.coordinates import SkyCoord
o=pd.read_csv('orbits.csv',comment='#');o.columns=['s','orb','a','b'];o=o[pd.to_numeric(o.s,errors='coerce').notna()];o.s=o.s.astype(int)
g=o.groupby('s').agg(a=('a','min'),b=('b','max'))
g['ja']=Time(list(g.a)).jd-2458000;g['jb']=Time(list(g.b)).jd-2458000
d=pd.read_csv('bts.csv')
c=SkyCoord(d.RA,d.Dec,unit=('hourangle','deg'));d['ra']=c.ra.deg;d['dec']=c.dec.deg;d['pt']=d.peakt.astype(float);d['mag']=pd.to_numeric(d.peakmag);d['name']=d.IAUID;d['src']='BTS'
r=pd.to_numeric(d.rise,errors='coerce')
z=pd.to_numeric(d.redshift,errors='coerce').fillna(0.03)
ia=d.type.str.startswith('SN Ia')
d['t0']=np.where(ia,d.pt-18*(1+z),d.pt-np.where(r>0,2.2*r,15))
d=d[['name','ZTFID','ra','dec','type','redshift','mag','pt','t0','src']]
rows=[]
for tr in re.findall(r'<tr>(.*?)</tr>',open('roch.html',errors='ignore').read(),re.S):
    td=[re.sub('<[^>]+>','',x).strip() for x in re.findall(r'<td>(.*?)</td>',tr,re.S)]
    if len(td)<14: continue
    try:
        m=float(td[9]);cc=SkyCoord(td[2],td[3],unit=('hourangle','deg'))
        jm=Time(td[10].replace('/','-')).jd-2458000;jd=Time(td[11].replace('/','-')).jd-2458000
    except Exception as e: continue
    if m<17.3 and td[7] not in('CV','nova','LBV','var','AGN'): rows.append(dict(name='SN'+td[0].replace('AT',''),ZTFID=td[13],ra=cc.ra.deg,dec=cc.dec.deg,type=td[7],redshift=td[8],mag=m,pt=jm,t0=jd-2,src='Roch'))
R=pd.DataFrame(rows);print('roch',len(R));print(R[['name','type','mag','pt','t0']].head(8))
if len(R): d=pd.concat([d,R[~R.name.isin(d.name)]])
def sec0(t): 
    return [s for s in g.index if g.ja[s]-1<=t<=g.jb[s]-0.5]
d['cand']=[[s for s in g.index if (g.ja[s]<p-(12 if str(y).startswith('SN Ia') else 2)) and (g.jb[s]>p-(20 if str(y).startswith('SN Ia') else 32))] for p,y in zip(d.pt,d.type)]
d=d[[any(s>=27 for s in x) for x in d.cand]]
print(len(d),'to query')
def q(rw):
    for k in range(4):
        try:
            j=requests.get(f'https://mast.stsci.edu/tesscut/api/v0.1/sector?ra={rw.ra}&dec={rw.dec}',timeout=40).json()
            return [(int(x['sector']),int(x['camera']),int(x['ccd'])) for x in j['results']]
        except Exception as e: pass
    return None
with ThreadPoolExecutor(2) as ex: d['secs']=list(ex.map(q,d.itertuples()))
print('failed',d.secs.isna().sum())
d['hit']=[[x for x in (s or []) if x[0] in c] for s,c in zip(d.secs,d.cand)]
allsec=sorted({x[0] for s in d.secs if s for x in s});print('max sectors',allsec[-6:])
d.to_pickle('all2.pkl')
h=d[d.hit.str.len()>0].sort_values('mag');h.to_pickle('hits2.pkl');h.drop(columns='secs').to_csv('hits2.csv',index=False);print(len(h));print(h[['name','type','mag','redshift','t0','hit','src']].to_string())
