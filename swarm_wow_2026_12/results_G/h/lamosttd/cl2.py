from gx import *
try:
    v=vizier_cone(52.01533,29.47381,4);print(len(v));[print(k,'|',(t or '')[:110]) for k,t in v.items()]
except Exception as e:print('VIZ FAIL',str(e)[:200])
