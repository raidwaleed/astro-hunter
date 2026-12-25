import sys,json,os
from concurrent.futures import ThreadPoolExecutor
import requests,time,zipfile,io
T={'E':(225.8725159,68.5482522,11),'A':(163.66887,-41.74887,15),'C':(190.2490,-31.7379,15),'D':(80.04421,-50.61488,11),'B':(295.34676,38.45796,15)}
S=requests.Session()
def g(u,p,n=6):
    for k in range(n):
        try:
            r=S.get(u,params=p,timeout=(15,150))
            if r.status_code==200: return r.content
            print(u,r.status_code,r.text[:100],flush=True)
        except Exception as e: print(repr(e)[:100],flush=True)
        time.sleep(3*2**k)
def one(a):
    k,s=a; ra,de,n=T[k]
    if os.path.exists(f'cut/{k}_{s}.fits'): return
    b=g('https://mast.stsci.edu/tesscut/api/v0.1/astrocut',dict(ra=ra,dec=de,x=n,y=n,units='px',sector=s))
    if b:
        z=zipfile.ZipFile(io.BytesIO(b))
        for i,nm in enumerate(z.namelist()):
            open(f'cut/{k}_{s}.fits' if i==0 else f'cut/{k}_{s}_{i}.fits','wb').write(z.read(nm))
        print('ok',k,s,len(b),flush=True)
os.makedirs('cut',exist_ok=True)
jobs=[]
for k in 'E':
    if k not in sys.argv[1]: continue
    j=json.loads(g('https://mast.stsci.edu/tesscut/api/v0.1/sector',dict(ra=T[k][0],dec=T[k][1])))
    ss=[int(r['sector']) for r in j['results']]
    print(k,[(r['sectorName']) for r in j['results']],flush=True)
    jobs+=[(k,s) for s in ss]
with ThreadPoolExecutor(5) as ex: list(ex.map(one,jobs))
print('done')
