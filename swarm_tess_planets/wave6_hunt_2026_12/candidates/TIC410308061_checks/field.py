"""Same ephemeris on every QLP star within 4' of the target: is a neighbour dipping deeper at the same time?"""
import numpy as np,subprocess,measure as M
from lc import load_star
from concurrent.futures import ThreadPoolExecutor as T
P,T0,D=0.8921262,0.0532612642,0.0399;ra,de=299.0285,-54.7157
S={}
for s in (13,27,67,94,104):
    for l in open(f'tl/s{s:04d}.csv'):
        a=l.split(',')
        try:x,y=float(a[1]),float(a[2])
        except:continue
        if abs(y-de)<4/60 and abs((x-ra)*np.cos(np.radians(de)))<4/60:S.setdefault(int(a[0]),[x,y,[]])[2].append(s)
def one(t):
    x,y,ss=S[t]
    try:m,g=load_star(t,ss,'cache_f');q=M.measure(g,P,T0,D)
    except Exception as e:return t,repr(e)[:60]
    return t,round(60*np.hypot((x-ra)*np.cos(np.radians(de)),y-de),2),ss,round(m['tmag'],2),{k:round(float(q[k]),2) for k in('depth_ppm','err_ppm','snr_red','red') if k in q},q.get('sectors')
print(len(S))
with T(3) as ex:
    for r in sorted(ex.map(one,S),key=lambda r:r[1] if isinstance(r[1],float) else 99):print(*r)
