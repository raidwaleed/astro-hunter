import sys;sys.path.insert(0,'/home/user/astro-hunter/swarm_wow_2026_12')
from tools import *
import numpy as np,pandas as pd,requests,io,time
from astropy.table import Table
from astropy.coordinates import SkyCoord
L=WORK+'/lists/exofop_%s_cache.csv'
a=pd.read_csv(L%'toi',low_memory=False);b=pd.read_csv(L%'ctoi',low_memory=False)
c=SkyCoord(a['RA'],a['Dec'],unit=('hourangle','deg'));a['r']=c.ra.deg;a['d']=c.dec.deg
b['r']=pd.to_numeric(b['RA']);b['d']=pd.to_numeric(b['Dec'])
z=pd.concat([x[['TIC ID','r','d','PM RA (mas/yr)','PM Dec (mas/yr)']] for x in (a,b)]).drop_duplicates('TIC ID').dropna(subset=['r','d'])
z.columns=['tic','r','d','pr','pd'];z=z.fillna(0)
# coordinates treated as J2000 -> 2017.5 (DR4 epoch)
z['d1']=z.d+z.pd*17.5/3.6e6; z['r1']=z.r+z.pr*17.5/3.6e6/np.cos(np.radians(z.d))
z.to_csv('hosts.csv',index=False);print(len(z))
out=[]
for i in range(0,len(z),400):
    t=Table.from_pandas(z.iloc[i:i+400][['tic','r1','d1']]);buf=io.BytesIO();t.write(buf,format='votable')
    q="select u.tic,g.source_id,g.ra,g.dec,g.parallax,g.parallax_error,g.pmra,g.pmdec,g.ruwe,g.phot_g_mean_mag as g,g.bp_rp,g.teff,g.logg,g.mh,g.radial_velocity as rv,g.radial_velocity_error as erv,u.r1,u.d1 from tap_upload.u as u join gaiadr4.gaia_source as g on 1=contains(point('ICRS',g.ra,g.dec),circle('ICRS',u.r1,u.d1,0.0008)) where g.phot_g_mean_mag<17.5"
    for k in range(6):
        try:
            r=requests.post(TAP['gaia']+'/sync',data=dict(REQUEST='doQuery',LANG='ADQL',FORMAT='csv',QUERY=q,UPLOAD='u,param:u',MAXREC='20000'),files={'u':buf.getvalue()},timeout=120,headers=UA)
            if r.ok and r.content[:3]==b'tic': out.append(pd.read_csv(io.BytesIO(r.content)));print(i,len(out[-1]),flush=True);break
            print(r.status_code,r.text[:300],flush=True)
        except Exception as e: print(repr(e)[:200],flush=True)
        time.sleep(4)
    else: raise SystemExit('FAILED chunk %d'%i)
pd.concat(out).to_csv('hosts_gaia.csv',index=False)
