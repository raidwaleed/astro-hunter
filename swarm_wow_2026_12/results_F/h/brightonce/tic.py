import requests,json,sys,pandas as pd
import os
r=pd.concat([pd.read_csv('u2.csv'),pd.read_csv("d2.csv"),pd.read_csv("blueup.g")]).drop_duplicates("source_id").set_index("source_id")
for i in map(int,sys.argv[1:]):
    x=r.loc[i]
    q={"service":"Mast.Catalogs.Tic.Cone","params":{"ra":x.ra,"dec":x.dec,"radius":0.0012},"format":"json"}
    try:
        d=requests.post('https://mast.stsci.edu/api/v0/invoke',data={'request':json.dumps(q)},timeout=40).json()['data']; d=sorted(d,key=lambda a:a['Tmag'] or 99)[0]
        print(i,{k:d[k] for k in('ID','TYC','HIP','Tmag','Teff','logg','lumclass','Jmag','Hmag','Kmag','w1mag','w2mag','w3mag','w4mag','ebv')},flush=True)
    except Exception as e: print(i,'FAIL',str(e)[:90],flush=True)
