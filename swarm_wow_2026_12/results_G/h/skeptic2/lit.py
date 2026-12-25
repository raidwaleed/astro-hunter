import requests,re,time
from concurrent.futures import ThreadPoolExecutor
K=['120581932685904128','3379522027909476352','1951974438885449984','1143749073667258240','5374644253706949632','275414495','138440897','162583323','0603+830','J0615','J061533','J2135','J213552','J1120-4','J112032','J0328','J032803','J0644']
def f(i):
    for u in (f'https://arxiv.org/html/{i}',f'https://arxiv.org/pdf/{i}'):
        try:
            r=requests.get(u,timeout=60)
            if r.status_code==200 and len(r.content)>20000:
                p='lit/'+i.replace('/','_')
                if 'pdf' in u:
                    open(p+'.pdf','wb').write(r.content); import subprocess; subprocess.run(['pdftotext','-layout',p+'.pdf',p+'.txt'],timeout=60); t=open(p+'.txt').read()
                else: t=re.sub(r'<[^>]+>',' ',r.text)
                t=re.sub(r'[\u2212\u2013]','-',re.sub(r'\s+',' ',t)); open(p+'.txt','w').write(t)
                return i,len(t),t[:0]+(re.search(r'<title>([^<]*)',r.text) or [0,''])[1].strip() if 'html' in u else '',{k:[t[max(0,m.start()-150):m.end()+200] for m in list(re.finditer(re.escape(k),t))[:2]] for k in K if k in t}
        except Exception as e: err=repr(e)[:80]
    return i,'FAIL'


import sys
with ThreadPoolExecutor(5) as x:
    for r in x.map(f,sys.argv[1:]): print(r,flush=True)
