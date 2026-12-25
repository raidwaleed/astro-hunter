import requests,pandas as pd
from concurrent.futures import ThreadPoolExecutor
def g(a):
    c,p,m0=a
    for _ in range(3):
        try:
            r=requests.get('https://api.alerce.online/ztf/v1/objects/',params=dict(classifier='lc_classifier',class_name=c,ranking=1,ndet=10,probability=.35,page_size=500,page=p,firstmjd=[m0,m0+400],count='false',order_by='probability',order_mode='DESC'),timeout=50)
            if r.ok:return r.json()['items']
        except Exception as e:pass
    print('FAIL',a,flush=True);return []
J=[(c,p,m) for c in('SNIa','SNIbc','SLSN','SNII') for m in range(58200,61400,400) for p in range(1,7)]
R=[]
with ThreadPoolExecutor(3) as ex:
    for a,x in zip(J,ex.map(g,J)):
        R+=x
        if a[1]==1:print(a,len(R),flush=True)
        pd.DataFrame(R).to_csv('alerce_sn.csv',index=False) if a[1]==6 else 0
print('done',len(R))
