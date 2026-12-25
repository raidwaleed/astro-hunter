import requests,json,pandas as pd,time
from concurrent.futures import ThreadPoolExecutor
p=pd.read_csv('pool.csv')
def q(ids):
    rq={"service":"Mast.Catalogs.Filtered.Tic","format":"json","params":{"columns":"ID,ra,dec,Tmag,Teff,rad,plx","filters":[{"paramName":"ID","values":[str(x) for x in ids]}]},"pagesize":5000,"page":1}
    for k in range(3):
        try:
            r=requests.post("https://mast.stsci.edu/api/v0/invoke",data={"request":json.dumps(rq)},timeout=60).json()
            if r.get('data'): return r['data']
        except Exception as e: pass
        time.sleep(2)
    print('FAIL');return []
with ThreadPoolExecutor(4) as x: R=sum(x.map(q,[p.tic.tolist()[a:a+400] for a in range(0,len(p),400)]),[])
t=pd.DataFrame(R);t['tic']=t.ID.astype(int);p=p.merge(t[['tic','Teff','rad','ra','dec','plx']],on='tic',how='left')
a=p[((p.Teff>6300)|p.Teff.isna()|p.oba)&(p.Tmag<12)&p.P.between(.45,6)].copy()
ctl=[355151781,160268882,63328020]
a['k']=(~a.tic.isin(ctl)).astype(int)*100+(a.Teff.isna()&~a.oba)*50+a.Tmag
a=a.sort_values('k');a.to_csv('poolA.csv',index=False);print(len(p),p.Teff.isna().sum(),len(a))
