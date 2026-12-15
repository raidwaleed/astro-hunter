"""Geometric predictions and catalogue cross-checks for future observations."""
from astropy.time import Time
from astropy.coordinates import get_body_barycentric
from pathlib import Path
import pandas as pd, numpy as np
# Gaia DR3 (J2016) and the VHS 473201216012 Ks observation epoch.
ra,dec=np.deg2rad([47.37202425865,-69.07423262286])
def xy(t):
    X,Y,Z=get_body_barycentric('earth',t).xyz.value
    par=np.array([X*np.sin(ra)-Y*np.cos(ra),(X*np.cos(ra)+Y*np.sin(ra))*np.sin(dec)-Z*np.cos(dec)])
    return (t.jyear-2016)*np.array([.029231,.055675])+.0064114*par
t0=Time(57665.158611,format='mjd')
rows=[]
for dates in ('2026-12-15','2027-04-05','2027-10-05','2028-10-05'):
    t=Time(dates)
    d=xy(t)-xy(t0)
    sep=np.linalg.norm(d)
    for f in (0.,.3,.58,.8,1.):
        rows.append(dict(date=dates,stationary=f,star_E=d[0],star_N=d[1],star_shift=sep,
                        expected_centroid=(1.-f)*sep,lag=f*sep))
pd.DataFrame(rows).to_csv('forecast.csv',index=False)
print(pd.DataFrame(rows).query("stationary==.58").round(4).to_string(index=False))

