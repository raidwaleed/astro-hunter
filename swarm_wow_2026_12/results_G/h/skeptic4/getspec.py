import requests,time,os
from concurrent.futures import ThreadPoolExecutor as T
b='https://data.sdss.org/sas/dr20/spectro/boss/redux/v6_2_1/spectra/daily/'
L=[]
for p in ('lite','full'):
    for m in (60621,60622): L.append(b+f'{p}/109XXX/109074/{m}/spec-109074-{m}-63050395805859940.fits')
    for f,m,c in [(104495,60439,63050395023328115),(104495,60442,63050395023328115)]+[(104587,m,63050396582018274) for m in (60255,60591,60615)]+[(100317,m,63050396582018274) for m in (60579,60580)]:
        if p=='full': L.append(b+f'{p}/{f//1000}XXX/{f}/{m}/spec-{f}-{m}-{c}.fits')
def g(u):
    o='spec/'+('full-' if '/full/' in u else 'lite-')+u.split('/')[-1]
    for k in range(8):
        try:
            r=requests.get(u,timeout=30)
            if r.ok: open(o,'wb').write(r.content);return o,len(r.content)
            if r.status_code==404:return o,404
            e=r.status_code
        except Exception as x:e=type(x).__name__
        time.sleep(1.5)
    return o,'FAIL',e
with T(4) as p:
    for x in p.map(g,L):print(x)
