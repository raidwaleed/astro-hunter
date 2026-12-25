import sys,os; os.environ['WOW_WORK']='/tmp/claude-0/s/189038049182/scratchpad/wow'
sys.path.insert(0,'/home/user/astro-hunter/swarm_wow_2026_12'); from tools import *
import json
g=gaia("select source_id,ra,dec from gaiadr4.gaia_source where source_id=264095786684872448"); ra,de=g.ra[0],g.dec[0]
from concurrent.futures import ThreadPoolExecutor
def cone(p):
    try: return json.loads(get("https://db.ztf.snad.space/api/v3/data/latest/circle/full/json",dict(ra=round(ra+p[0]/3600/np.cos(np.radians(de)),6),dec=round(de+p[1]/3600,6),radius_arcsec=58),timeout=40,tries=2))
    except Exception as e: print(repr(e)[:120]); return {}
P=[(0,0)]+[(110*a,110*b) for a in(-2,-1,0,1,2) for b in(-2,-1,0,1,2) if (a,b)!=(0,0)]
j={}
for r in ThreadPoolExecutor(3).map(cone,P): j.update(r)
def grab(o): 
    a=np.array([(p['mjd'],p['mag']) for p in o['lc']]); return a
objs=[]
for oid,o in j.items():
    m=o['meta']; a=grab(o); r=np.hypot((m['coord']['ra']-ra)*np.cos(np.radians(de)),m['coord']['dec']-de)*3600
    if len(a)>150: objs.append((r,m['filter'],m['fieldid'],a))
T=[o for o in objs if o[0]<1.5]; print(len(objs),[(round(o[0],2),o[1],o[2],len(o[3]),round(np.median(o[3][:,1]),2)) for o in T])
for r,f,fd,a in T:
    q=np.median(a[a[:,0]>59000,1]) if (a[:,0]>59000).any() else np.median(a[:,1])
    C=[o for o in objs if o[0]>5 and o[1]==f and o[2]==fd and abs(np.median(o[3][:,1])-np.median(a[:,1]))<2]
    # field correction per night
    nn=np.floor(a[:,0]); out=[]
    for n in np.unique(nn):
        v=np.median(a[nn==n,1])-q; c=[]
        for o in C:
            z=np.floor(o[3][:,0])==n
            if z.any():
                late=o[3][:,0]>59000; c.append(np.median(o[3][z,1])-np.median(o[3][late,1] if late.sum()>10 else o[3][:,1]))
        if len(c)>=3: out.append((n,v-np.median(c),1.48*np.median(abs(np.array(c)-np.median(c))),len(c)))
    out=np.array(out)
    if len(out)<20: continue
    sd=1.48*np.median(abs(out[:,1]-np.median(out[:,1])))
    print(f,fd,'nights',len(out),'scatter %.3f'%sd,'controls',len(C)); print('  deep:',[(int(x[0]),round(x[1],3),round(x[2],3)) for x in out if x[1]>.045]); print('  bright:',[(int(x[0]),round(x[1],3)) for x in out if x[1]<-.045])
    e=[round(x[1],3) for x in out if 58755<=x[0]<=58771]; print('  58755-58771:',e)
