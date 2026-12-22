"""Same ephemeris on every QLP star near the target.  tic p t0 dur ra dec sectors radius_arcmin"""
import sys,numpy as np,measure as M
from lc import load_star
from concurrent.futures import ThreadPoolExecutor as T
P,T0,D,ra,de=map(float,sys.argv[2:7]);SS=[int(x) for x in sys.argv[7].split(',')];R=float(sys.argv[8]);S={}
for s in SS:
    try:f=open(f'tl/s{s:04d}.csv')
    except OSError:continue
    for l in f:
        a=l.split(',')
        try:x,y=float(a[1]),float(a[2])
        except Exception:continue
        if abs(y-de)<R/60 and abs((x-ra)*np.cos(np.radians(de)))<R/60:S.setdefault(int(a[0]),[x,y,[]])[2].append(s)
def one(t):
    x,y,ss=S[t]
    try:m,g=load_star(t,ss,'cache_f');q=M.measure(g,P,T0,D)
    except Exception as e:return t,99.,repr(e)[:60]
    return t,round(60*np.hypot((x-ra)*np.cos(np.radians(de)),y-de),2),ss,round(m['tmag'],2),{k:round(float(q[k]),1) for k in('depth_ppm','err_ppm','snr_red')}
print(len(S),'stars')
with T(6) as ex:
    for r in sorted(ex.map(one,S),key=lambda r:r[1]):print(*r)
