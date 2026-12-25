import requests
A='https://api.lsst.fink-portal.org/api/v1/'
for kw in ({'radius':1800},{'radius':1800,'n':2000,'startdate':'2026-06-20 00:00:00','stopdate':'2026-07-15 00:00:00'},{'radius':600}):
    r=requests.post(A+'conesearch',json={'ra':'60.9537','dec':'-49.9177',**kw,'output-format':'json'},timeout=60); print(kw,r.status_code,len(r.text),r.text[:300])
