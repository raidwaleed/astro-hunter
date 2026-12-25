import requests,re,sys,os
from concurrent.futures import ThreadPoolExecutor as T
B='https://nasa-heasarc.s3.amazonaws.com/'
def ls(o):
    r=requests.get(B,params={'list-type':'2','prefix':f'xmm/data/rev0/{o}/PPS/','max-keys':'1000'},timeout=40).text; k=re.findall(r'<Key>([^<]+)</Key>',r)
    if not k: r=requests.get(B,params={'list-type':'2','prefix':f'xmm/data/rev1/{o}/PPS/','max-keys':'1000'},timeout=40).text; k=re.findall(r'<Key>([^<]+)</Key>',r)
    return k
want=[]
for o in('0764100801','0744940101'):
    k=ls(o); print(o,len(k)); q=[x for x in k if re.search(r'(PN|M1|M2)\w+(EXPMAP8|IMAGE_8|EVLI|IEVLI)',x) and x.lower().endswith(('ftz','fit','fits','fits.gz'))]; print([os.path.basename(x) for x in q][:20]); want+=q
def g(x):
    f=os.path.basename(x)
    if not os.path.exists(f) or os.path.getsize(f)<1000: open(f,'wb').write(requests.get(B+x,timeout=50).content)
    return f,os.path.getsize(f)
with T(6) as p:
    for r in p.map(g,want): print(r)
