import sys; sys.path.insert(0,'/home/user/astro-hunter/swarm_wow_2026_12')
from tools import *
def spec(ra,dec,r=5/3600):
    o=[]
    for T,rc,dc,x in [('desi_dr1.zpix','mean_fiber_ra','mean_fiber_dec','z,zwarn,spectype'),('sdss_dr17.specobj','ra','dec','z,zwarning,class')]:
        d=r/max(.1,__import__('math').cos(__import__('math').radians(dec)))
        try:
            q=tap('noirlab',f"select {rc},{dc},{x} from {T} where {rc} between {ra-d} and {ra+d} and {dc} between {dec-r} and {dec+r}",budget_s=60)
            for a in q.values: o.append((T[:4],round((a[0]-ra)*3600*__import__('math').cos(__import__('math').radians(dec)),1),round((a[1]-dec)*3600,1))+tuple(a[2:]))
        except Exception as e:o.append((T,'FAILED',str(e)[:80]))
    return o
if __name__=='__main__':
    for a in sys.argv[1:]:
        n,r,d=a.split(',');print(n,spec(float(r),float(d)),flush=True)
