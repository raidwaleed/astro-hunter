import requests,sys,re,os
from concurrent.futures import ThreadPoolExecutor
os.makedirs('lc',exist_ok=True); B='https://stpubdata.s3.amazonaws.com/'
def one(a):
    tic,s=a;x=f'{tic:016d}';p=f'lc/{tic}_{s}.fits'
    if os.path.exists(p): return None
    for k in range(4):
        try:
            r=requests.get(B,params={'list-type':2,'prefix':f'tess/public/tid/s{s:04d}/{x[:4]}/{x[4:8]}/{x[8:12]}/{x[12:]}/'},timeout=20); r.raise_for_status()
            u=[z for z in re.findall('<Key>(.*?)</Key>',r.text) if z.endswith('s_lc.fits') and 'fast' not in z]
            if not u: return None
            r=requests.get(B+u[0],timeout=40); r.raise_for_status(); open(p,'wb').write(r.content); return p
        except Exception as e: err=repr(e)[:120]
    return (tic,s,'FAILED',err)
J=[(int(t),s) for t,ss in((275414495,(55,56,82,83)),(138440897,(20,40,47,53,59,60)),(277565268,(15,16,55,56,75,76,82,83))) for s in ss]
with ThreadPoolExecutor(8) as ex: print([r for r in ex.map(one,J)])
