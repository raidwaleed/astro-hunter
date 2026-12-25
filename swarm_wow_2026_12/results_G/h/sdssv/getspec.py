import requests,json,sys,os,time
from concurrent.futures import ThreadPoolExecutor as T
ids=[116633596,67617330,75983028,67848554,91797630,93024263]
S=requests.Session()
def dl(l):
    f='dl/spec/'+l.split('/')[-1]
    for k in range(8):
        try:
            r=S.get('https://data.sdss.org/sas/'+l,timeout=25)
            if r.status_code==200: open(f,'wb').write(r.content); return f
            if r.status_code==404: return f+' 404'
        except Exception as e: time.sleep(1)
    return f+' FAILED'
L=[]
for i in ids:
    try: j=S.get(f'https://api.sdss.org/valis/target/pipelines/{i}',params=dict(pipe='boss',release='DR20'),timeout=25).json(); a=[x['location'] for x in j['boss'] if x.get('coadd')=='daily']; print(i,len(a)); L+=a
    except Exception as e: print(i,'api fail',repr(e)[:100])
with T(5) as p:
    for r in p.map(dl,sorted(set(L))): print(r)
