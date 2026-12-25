import requests,json
T={'J2022':(305.7170,37.7390),'J0353':(58.3156,9.9426),'J1620':(245.0392,12.9465)}
for n,(r,d) in T.items():
    for v in ('latest','dr23','dr17'):
        try:
            x=requests.get(f'https://db.ztf.snad.space/api/v3/data/{v}/circle/full/json',params=dict(ra=r,dec=d,radius_arcsec=2),timeout=60)
            print(n,v,x.status_code,len(x.text))
            if x.ok:
                j=x.json(); json.dump(j,open(f'ztf_{n}.json','w'))
                for k,o in j.items(): print(k,o['meta'],len(o['lc']),o['lc'][0])
                break
        except Exception as e: print(n,v,repr(e)[:200])
