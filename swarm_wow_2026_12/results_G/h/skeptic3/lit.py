import sys,re;sys.path.insert(0,'/home/user/astro-hunter/swarm_wow_2026_12')
from tools import *
import requests
N={'A':['158406087','7732-2225','5390050335756327040','TYC 7732 2225'],'B':['139103312','HIP 96866','HIP96866','186120','2049132405932583680','+38 3667'],'C':['131133986','HIP 61893','HIP61893','110259','110258','6160666115465003904'],'D':['219422823','4772544432132063616']}
for a in ('2605.19000','2608.13895','2603.22597','2608.12474','2506.14869','2508.01156','2611.37910','2407.18621','2009.11851'):
    for u in (f'https://arxiv.org/html/{a}',f'https://ar5iv.labs.arxiv.org/html/{a}'):
        try:
            b=get(u,tries=2,timeout=50,ok404=True)
            if b is None: continue
            x=re.sub(r'<[^>]+>',' ',b.decode('utf8','replace'));x=re.sub(r'\s+',' ',x)
            hit={k:[(n,x[max(0,x.find(n)-150):x.find(n)+250]) for n in v if n in x] for k,v in N.items()}
            print(a,len(x),x[:90],{k:v for k,v in hit.items() if v},flush=True);break
        except Exception as e: print(a,u,repr(e)[:100],flush=True)
for q in ('219422823','158406087','139103312','131133986','4772544432132063616','"heartbeat stars" Gaia DR4','"heartbeat star" periastron TESS','RAVEN TESS candidates','halo star planet candidate TESS','Gaia DR4 periastron'):
    try:
        j=requests.get('https://zenodo.org/api/records',params={'q':q,'size':10,'sort':'mostrecent'},timeout=40).json()
        print('ZEN',q,j['hits']['total'],[(h['id'],h['metadata']['title'][:90],h['created'][:10]) for h in j['hits']['hits']],flush=True)
    except Exception as e: print('ZEN FAIL',q,repr(e)[:100],flush=True)
r=requests.get('https://zenodo.org/api/records/19661443',timeout=40).json();print(r['metadata']['title'],r['metadata']['description'][:1200],[(f['key'],f['size']) for f in r['files']])
