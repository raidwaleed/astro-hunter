import requests,pandas as pd,io
from astropy.coordinates import SkyCoord
import astropy.units as u
L=[]
d=pd.read_csv('pylenscat/lenscat/data/catalog.csv');L.append(pd.DataFrame(dict(name=d['name'],ra=d['RA [deg]'],dec=d['DEC [deg]'],z=d.zlens,typ=d.type,grade=d.grading,ref=d.ref)))
for c in ['J/A+A/642/A148/sugohi','J/ApJ/909/27/cand','J/ApJ/894/78/lens','J/A+A/653/L6/table1','J/A+A/644/A163/table1','J/ApJS/243/17/table1','J/ApJ/682/964/table4','J/A+A/662/A4/tableb1','J/A+A/662/A4/tableb2','J/A+A/668/A73/table1','J/A+A/668/A73/table2','J/ApJ/954/68/tableb1','J/MNRAS/484/3879/tablea1']:
    t=requests.get('https://vizier.cfa.harvard.edu/viz-bin/asu-tsv',params={'-source':c,'-out.max':'50000','-out.add':'_RAJ2000,_DEJ2000','-out':'_RAJ2000,_DEJ2000'},timeout=60).text
    rows=[l.split('\t') for l in t.splitlines() if l and l[0]!='#']
    pts=[]
    for r in rows:
        try: pts.append((float(r[0]),float(r[1])))
        except: pass
    print(c,len(pts)); L.append(pd.DataFrame(dict(name=c,ra=[p[0] for p in pts],dec=[p[1] for p in pts],typ='galaxy',grade='?',ref=c)))
for f in ['track_einstein_rings/raw_candidates.csv','swarm_einstein_rings/wave2/vetted_einstein_rings.csv']:
    d=pd.read_csv('/home/user/astro-hunter/'+f);L.append(pd.DataFrame(dict(name=d.candidate_id,ra=d.ra_deg,dec=d.dec_deg,typ='repo',grade='repo',ref=f)))
a=pd.concat(L,ignore_index=True).dropna(subset=['ra','dec']);print(len(a))
c=SkyCoord(a.ra.values*u.deg,a.dec.values*u.deg)
from astropy.coordinates import search_around_sky
i,j,_,_=search_around_sky(c,c,3*u.arcsec)
import numpy as np
lo=np.arange(len(a));np.minimum.at(lo,i,j);a=a[lo==np.arange(len(a))].reset_index(drop=True)
print('unique',len(a),(a.dec>-30).sum());print(a.typ.value_counts());print(a.ref.value_counts().head(25))
a.to_csv('lenses.csv',index=False)
