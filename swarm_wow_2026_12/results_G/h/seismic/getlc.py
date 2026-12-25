import sys,re,requests,os,time
from concurrent.futures import ThreadPoolExecutor
ids=[int(x) for x in sys.argv[1:]]
def g(u,p=None):
    for i in range(3):
        try:
            r=requests.get(u,timeout=60); 
            if r.ok: return r.content
        except Exception as e: err=e
        time.sleep(2)
    print('FAIL',u)
jobs=[]
for k in ids:
    s=f'{k:09d}'; b=f'https://archive.stsci.edu/missions/kepler/lightcurves/{s[:4]}/{s}/'
    t=g(b)
    f=sorted(set(re.findall(r'kplr\d{9}-\d{13}_llc.fits',(t or b'').decode()))); print(k,len(f),flush=True)
    os.makedirs(f'lc/{k}',exist_ok=True)
    jobs+= [(b+x,f'lc/{k}/{x}') for x in f if not os.path.exists(f'lc/{k}/{x}')]
def d(j):
    c=g(j[0]); 
    if c: open(j[1],'wb').write(c)
with ThreadPoolExecutor(6) as e: list(e.map(d,jobs))
print('done',len(jobs))
