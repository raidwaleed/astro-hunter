import pandas as pd,requests,time
from hec import hec
from known import near
h=hec().set_index('PGC'); v=pd.read_csv('v_id.csv',low_memory=False).set_index('id')
a=pd.concat([pd.read_csv('lc_tapb.csv'),pd.read_csv('lc_s3s.csv')]).drop_duplicates(['id','mjd'])
for i in ('V0168','P59828','V0960','P55000','P60610','V0420','V0468','V0651','V1297','V1177','P46276'):
    d=a[a.id==i]; p=int(i[1:]) if i[0]=='P' else int(v.PGC[i]); g=h.loc[p]; ra,de=d.ra.median(),d.dec.median()
    try:
        J=requests.get('https://api.alerce.online/ztf/v1/objects/',params=dict(ra=ra,dec=de,radius=4),timeout=25).json()['items']; J=[(x['oid'],x['ndet'],round(x['firstmjd']),round(x['lastmjd'])) for x in J]
    except Exception as e: J='ALeRCE FAILED'
    print(i,p,round(ra,5),round(de,5),'D',g.D,'LTIR',g.logLTIR,'SFR',g.logSFRGSW,'W34',g.W3mag,g.W4mag,near(ra,de),J,'\n  W1',d.w1.round(2).tolist(),'\n  W2',d.w2.round(2).tolist())
