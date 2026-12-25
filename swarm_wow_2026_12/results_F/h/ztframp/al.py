import pandas as pd,numpy as np
from astropy.coordinates import SkyCoord; import astropy.units as u
a=pd.read_csv('alerts.csv',skipinitialspace=True); a.columns=[c.strip().strip('#') for c in a.columns]; print(len(a),list(a.columns))
r=pd.read_csv('ztfstat.csv'); A=SkyCoord(a['RaDeg'].values*u.deg,a['DecDeg'].values*u.deg)
i,s,_=SkyCoord(r.ra.values*u.deg,r.dec.values*u.deg).match_to_catalog_sky(A); m=s.arcsec<2
r['alert']=np.where(m,a['Name'].values[i],''); r['acls']=np.where(m,a['Class'].values[i],''); r['acom']=np.where(m,a['Comment'].values[i],'')
r.to_csv('ztfstat2.csv',index=False); print('alerts',m.sum())
s=r[(r.zr_ch.abs()>.6)&(r.zr_rho.abs()>.75)|(r.zg_ch.abs()>.7)&(r.zg_rho.abs()>.75)].sort_values('zr_ch')
pd.set_option('display.width',260)
print(s['source_id ra dec b gmed tr bp_rp parallax parallax_error pm zg_ch zg_rho zr_ch zr_rho zr_r2 cls alert acls acom'.split()].round(3).to_string(max_colwidth=60))
