import requests,re
from concurrent.futures import ThreadPoolExecutor as T
def f(i):
    for u in (f'https://arxiv.org/html/{i}',f'https://arxiv.org/html/{i}v1',f'https://ar5iv.labs.arxiv.org/html/{i}'):
        try:
            r=requests.get(u,timeout=40)
            if r.ok and len(r.text)>20000: return i,u,re.sub(r'\s+',' ',re.sub('<[^>]+>',' ',r.text))
        except Exception as e: pass
    return i,None,''
K=['4835899632154347520','93024263','J0344','WDJ0344','0344-45','0344−45','2121629147470776704','67617330','J1818','303768056000635776','116633596','J0139+31','TU Tri','V446']
if __name__=="__main__":
 with T(4) as p:
    for i,u,t in p.map(f,['2611.35579','2509.02906','2607.27960','2612.21534']):
        print(i,u,len(t),t[:160]);
        for k in K:
            for m in list(re.finditer(re.escape(k),t))[:3]: print('   ',k,t[max(0,m.start()-100):m.end()+120])
        if i=='2611.35579':
            for m in list(re.finditer(r'zenodo|github|Data availability|machine-readable|SDSS',t,re.I))[:14]:print('  >',t[max(0,m.start()-120):m.end()+200])
