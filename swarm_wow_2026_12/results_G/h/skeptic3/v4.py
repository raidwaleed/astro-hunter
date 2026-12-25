import sys,re;sys.path.insert(0,'/home/user/astro-hunter/swarm_wow_2026_12')
from tools import *
for c in ('J/MNRAS/491/5248','J/ApJ/743/184'):
    t=vizier_rows(c,190.24826,-31.73811,30); print('\n'.join(l[:200] for l in t.splitlines() if l and not l.startswith('#Col'))[:3500])
for u in ('https://arxiv.org/html/1911.05197','https://ar5iv.labs.arxiv.org/html/1911.05197'):
    pass
b=get('https://export.arxiv.org/api/query',{'search_query':'ti:"Pan-Pacific Planet Search"','max_results':15}).decode();E=re.findall(r'<entry>\s*<id>(.*?)</id>.*?<title>(.*?)</title>',b,re.S);print(E)
for a,ti in E:
    i=a.split('/')[-1]
    try:
        x=get(f'https://ar5iv.labs.arxiv.org/html/{re.sub("v[0-9]+$","",i)}',tries=2,timeout=40,ok404=True)
        if x is None: print(i,'no html');continue
        x=re.sub(r'\s+',' ',re.sub(r'<[^>]+>',' ',x.decode('utf8','replace')))
        print(i,len(x),[x[max(0,m.start()-250):m.end()+250] for m in re.finditer('110238',x)][:4])
    except Exception as e: print(i,'FAIL',repr(e)[:80])
