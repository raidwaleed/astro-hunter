import sys; sys.path.insert(0,'/home/user/astro-hunter/swarm_wow_2026_12')
from tools import *
import warnings;warnings.filterwarnings('ignore')
from concurrent.futures import ThreadPoolExecutor
h=pd.read_csv('hits.csv'); k=h[h.Shi>0.8*h.Stop]
CATS=['B/vsx/vsx','J/ApJS/249/18/table2','B/cb/cbdata','J/MNRAS/508/3877/maincat']
def one(r):
    o=[]
    try:
        t=vizier_rows('B/vsx/vsx',r.ra,r.dec,4,3); L=[l for l in t.splitlines() if l and l[0]!='#']
        H=L[0].split('\t') if L else []; 
        for l in L[3:]:
            z=dict(zip([a.strip() for a in H],[a.strip() for a in l.split('\t')])); o.append('VSX:%s|%s|P=%s'%(z.get('Name'),z.get('Type'),(float(z['Period'])*1440 if z.get('Period') else '-')))
    except Exception as e: o.append('VSX FAIL '+str(e)[:60])
    return o
if __name__=='__main__':
    import json,os
    C=json.load(open('vsx.json')) if os.path.exists('vsx.json') else {}
    def two(r):
        q=str(r.sid)
        if q not in C:
            C[q]=one(r); json.dump(dict(C),open(f'vsx.json.t{q}','w')); os.replace(f'vsx.json.t{q}','vsx.json')
        return C[q]
    with ThreadPoolExecutor(3) as p: list(p.map(two,k.sort_values('Shi').itertuples()))
    print('DONE',len(C))
