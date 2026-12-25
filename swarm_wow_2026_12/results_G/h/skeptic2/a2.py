from t import *
import concurrent.futures as cf
P=dict(A=(52.01533,29.47381),B=(323.96681,37.23934),C=(93.88867,83.01952),D=(170.13362,-46.97504),E=(101.20046,23.08789))
def f(k):
    try: return k,vizier_cone(*P[k],r_arcsec=5)
    except Exception as e: return k,'FAIL '+repr(e)[:200]
with cf.ThreadPoolExecutor(3) as x:
    for k,v in x.map(f,P):
        print('==',k); 
        if isinstance(v,dict):
            for a,b in v.items(): print(a,b)
        else: print(v)
        sys.stdout.flush()
