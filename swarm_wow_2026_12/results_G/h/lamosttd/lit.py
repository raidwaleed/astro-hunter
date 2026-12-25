import requests,re,html
from concurrent.futures import ThreadPoolExecutor
import pandas as pd
d=pd.read_csv('mrs_gaia.csv',dtype={'dr4_source_id':'Int64'}).set_index('uid');g=pd.read_csv('good.csv').head(60)
def f(a):
    for u in(f'https://arxiv.org/html/{a}',f'https://ar5iv.labs.arxiv.org/html/{a}'):
        try:
            r=requests.get(u,timeout=60)
            if r.ok and len(r.text)>20000:open(f's/{a}.html','w').write(r.text);return a,html.unescape(re.sub(r'<[^>]+>',' ',r.text)),u
        except Exception:pass
    return a,None,None
A=['2612.29017','2609.30764','2608.03098','2603.09210','2602.05421','2405.09825','2411.08837','2303.06083','2209.00765','2207.05434','2412.02625','2612.25937','2406.17340','2612.14055']
with ThreadPoolExecutor(5) as ex:
    for a,t,u in ex.map(f,A):
        if not t:print(a,'NO FULL TEXT');continue
        t=re.sub(r'\s+',' ',t);hits=[]
        for x in g.uid:
            r=d.loc[x];ra=r.ra/15;h=int(ra);m=int((ra-h)*60);de=abs(r.dec);dd=int(de);dm=int((de-dd)*60)
            for k in(str(r.gp),str(r.dr4_source_id),f'J{h:02d}{m:02d}'+'S',):
                if k in t:hits.append((x,k))
            for s in('+','−','-'):
                if re.search(rf'{h:02d}{m:02d}(\d\d(\.\d+)?)?\s*[+]\s*{dd:02d}{dm:02d}',t):hits.append((x,'coord'));break
            if re.search(rf'{h:02d}[: h]{{1,3}}{m:02d}[: m]',t) and re.search(rf'\+\s*{dd:02d}[: ]{{1,3}}{dm:02d}',t):hits.append((x,'sexa?'))
        print(a,len(t),u,hits,flush=True)
        i=t.find('Data availability');j=[m.start() for m in re.finditer('zenodo|github|machine-readable|vizier',t,re.I)][:4]
        for q in j:print('    ..',t[max(0,q-120):q+130])
