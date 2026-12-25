from t import *
import concurrent.futures as cf
J=[('A','J/A+A/588/A103',52.01533,29.47381,60),('A','IX/69',52.01533,29.47381,60),('B','J/AJ/156/241',323.96681,37.23934,6),('C','J/AJ/156/241',93.88867,83.01952,6),('A','J/AJ/156/241',52.01533,29.47381,6),('B','II/366',323.96681,37.23934,6),('B','J/ApJS/249/18',323.96681,37.23934,6),('A','I/357/tbooc',52.01533,29.47381,5),('A','IX/10A',52.01533,29.47381,60)]
def g(j):
    try: x=vizier_rows(*j[1:4],j[4],5); return j[:2],re.findall(r'#Title:.*|#Name:.*|\((?:Boller|Merloni|Heinze|Chen|Jay)[^)]*\)',x)[:2],'\n'.join(l[:300] for l in x.splitlines() if l and l[0]!='#')
    except Exception as e: return j[:2],'','FAIL '+repr(e)[:120]
def h(_):
    d=gaia("select * from gaiadr4.vari_classifier_result where source_id in (3379522027909476480,1951974438885449984,1143749073667258240,5374644253706949632)"); o=[]
    for r in d.to_dict('records'): p={k:v for k,v in r.items() if k.startswith('prob_')}; o.append((r['source_id'],sorted(p.items(),key=lambda z:-z[1] if z[1]==z[1] else 0)[:3]))
    return 'cls',o,''
def l(_):
    o=[]
    for s in (1143749073667258240,5374644253706949632):
        try:o.append((s,dr4_lists(s)))
        except Exception as e:o.append((s,'FAIL',repr(e)[:100]))
    return 'lists',o,''
with cf.ThreadPoolExecutor(5) as x:
    F=[x.submit(g,j) for j in J]+[x.submit(h,0),x.submit(l,0)]
    for f in cf.as_completed(F):
        try:print(*f.result(),flush=True)
        except Exception as e:print('ERR',repr(e)[:200])
