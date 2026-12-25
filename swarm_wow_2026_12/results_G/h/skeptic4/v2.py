import sys;sys.path.insert(0,'/home/user/astro-hunter/swarm_wow_2026_12')
from tools import *
from concurrent.futures import ThreadPoolExecutor as T
# whole-catalogue position dump for small lists, then own match (control = number of rows returned)
from astropy.coordinates import SkyCoord,Angle
import astropy.units as u
P=SkyCoord([56.14178,274.6015,24.81384],[-45.50044,46.95593,31.40533],unit='deg')
def f(s):
    try:
        t=get("https://vizier.cfa.harvard.edu/viz-bin/asu-tsv",{"-source":s,"-out.max":"20000","-out":"_RAJ2000,_DEJ2000,*"},host="vizier",timeout=90).decode('utf8','replace')
        n=0;hit=[];near=[]
        for l in t.splitlines():
            q=l.split('\t')
            try:c=SkyCoord(float(q[0]),float(q[1]),unit='deg')
            except Exception:continue
            n+=1;d=c.separation(P).arcsec
            if d.min()<15:hit.append((int(d.argmin()),round(d.min(),1),l[:200]))
        return s,'rows',n,hit
    except Exception as e:return s,'FAIL',repr(e)[:150]
S=['J/ApJ/889/49','J/ApJ/894/53','J/ApJ/950/141','J/MNRAS/486/2169','J/A+A/673/A90','J/A+A/650/A205','J/MNRAS/474/4322']
S=['J/ApJ/889/49','J/ApJ/894/53','J/ApJ/950/141','B/cb/cbdata','B/cb/pcbdata','J/MNRAS/458/3808']
with T(3) as p:
    for r in p.map(f,S):print(str(r)[:900],flush=True)
