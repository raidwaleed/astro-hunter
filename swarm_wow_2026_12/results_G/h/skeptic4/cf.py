import requests,time,os
from concurrent.futures import ThreadPoolExecutor as T
b='https://data.sdss.org/sas/dr20/spectro/boss/redux/v6_2_1/fields/109XXX/109074/'
F=["spCFrame-b2-00042695.fits","spCFrame-b2-00042746.fits"]
def g(n):
    for k in range(10):
        try:
            r=requests.head(b+n,timeout=20); sz=int(r.headers.get('content-length',0))
            if r.status_code==404: return n,404
            if sz>95e6: return n,'big',sz
            r=requests.get(b+n,timeout=110)
            if r.ok and len(r.content)==sz: open('spec/'+n,'wb').write(r.content);return n,sz
        except Exception as e: err=repr(e)[:80]
        time.sleep(1)
    return n,'FAIL'
with T(4) as p:
    for x in p.map(g,F):print(x)
