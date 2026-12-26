import sys,requests
from concurrent.futures import ThreadPoolExecutor as T
def q(s):
    for k in range(2):
        try:
            r=requests.post('https://gea.esac.esa.int/tap-server/tap/sync',data=dict(REQUEST='doQuery',LANG='ADQL',FORMAT='csv',QUERY=s),timeout=40)
            if r.ok: return r.text[:1500]
            e=(r.status_code,r.text[:200])
        except Exception as x: e=repr(x)[:100]
    return e
