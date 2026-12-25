import requests,sys,json,pandas as pd
def get(ra,dec,r=1.2):
    for dr in('dr24','dr23','latest'):
        u=f'https://db.ztf.snad.space/api/v3/data/{dr}/circle/full/json'
        x=requests.get(u,params=dict(ra=ra,dec=dec,radius_arcsec=r),timeout=60)
        if x.ok and x.json():
            o=[]
            for k,v in x.json().items():
                for p in v['lc']: o.append((k,v['meta']['filter'],v['meta']['coord']['ra'],v['meta']['coord']['dec'],p['mjd'],p['mag'],p['magerr']))
            return dr,pd.DataFrame(o,columns='oid filt ra dec mjd mag err'.split())
        print(dr,x.status_code)
for n,ra,d in(('J2022',305.7170,37.7390),('J0353',58.3156,9.9426),('J1620',245.0392,12.9465),('fader',29.097555,59.160277)):
    dr,t=get(ra,d); t.to_csv(n+'_ztf.csv',index=False); print(n,dr,t.groupby(['oid','filt','ra','dec']).size().to_string())
