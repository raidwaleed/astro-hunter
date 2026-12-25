import sys; sys.path.insert(0,'/home/user/astro-hunter/swarm_wow_2026_12')
from tools import *
for o in (11232,11801):
    base=f'https://cxc.cfa.harvard.edu/cdaftp/byobsid/{o%10}/{o}/primary/'
    try:
        h=get(base).decode(); fs=sorted(set(re.findall(r'href="(acisf[^"]*evt2\.fits\.gz)"',h))); print(o,fs,flush=True)
        for f in fs: open(WORK+'/recheck/chandra/'+f,'wb').write(get(base+f,timeout=300)); print('ok',f,flush=True)
    except Exception as e: print(o,'FAILED',repr(e)[:300],flush=True)
