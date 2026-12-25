from t import *
import requests
for q in ["select top 20 specobjid,plate,mjd,fiberid,ra,dec,z,zerr,class,subclass,run2d,instrument from specobjall where ra between 93.86 and 93.92 and dec between 83.017 and 83.022","select top 20 specobjid,plate,mjd,fiberid,ra,dec,z,zerr,class,subclass,run2d from specobjall where ra between 323.965 and 323.968 and dec between 37.238 and 37.241"]:
  for u in ('https://skyserver.sdss.org/dr20/SkyServerWS/SearchTools/SqlSearch','https://skyserver.sdss.org/dr18/SkyServerWS/SearchTools/SqlSearch'):
    try: r=requests.get(u,params=dict(cmd=q,format='csv'),timeout=40); print(r.status_code,r.text[:1500])
    except Exception as e: print('FAIL',u,repr(e)[:120])
