import sys,os,json
sys.path.insert(0,'/home/user/astro-hunter/swarm_tess_planets/wave6_hunt_2026_12');os.environ['NUMBA_CACHE_DIR']='nb'
sys.dont_write_bytecode=True
import numpy as np,pandas as pd,lc,measure as M,search as S
from tess_stars2px import tess_stars2px_function_entry as f
h=pd.read_csv('halo_toi.csv')
raw={}
T=pd.concat([pd.read_csv('../../lists/exofop_toi_cache.csv',low_memory=False).rename(columns={'Epoch (BJD)':'t0'})[['TIC ID','t0','Period (days)','Duration (hours)']],
 pd.read_csv('../../lists/exofop_ctoi_cache.csv',low_memory=False).rename(columns={'Transit Epoch (BJD)':'t0','Duration (hrs)':'Duration (hours)'})[['TIC ID','t0','Period (days)','Duration (hours)']]]).drop_duplicates('TIC ID').set_index('TIC ID')
out=[]
for tic in map(int,sys.argv[1].split(',')):
    r=h[h.ID==tic].iloc[0];e=T.loc[tic]
    s=f(tic,r.ra,r.dec)[3];s=sorted(set(int(x) for x in s if 0<x<=109))
    m,seg=lc.load_star(tic,s,'lcs')
    c=[x for x in (S.clean_segment(g,'det') for g in seg) if x]
    o=dict(tic=tic,vtot=r.vtot,mh=r.mh_gspphot,secs=[g['sector'] for g in seg],P=e['Period (days)'],Dh=e['Duration (hours)'],t0=e.t0-2457000)
    rad=float(r.rad);mass=0.8
    q=S.search(c,rad,mass);o['blind']={k:round(float(v),4) for k,v in q.items()}
    if o['P']>0:
        d=max(o['Dh'],.8)/24
        # coherent refine around the listed period
        z=S.refine(c,o['P'],0.002*o['P'],rad,mass);o['ref']={k:round(float(v),5) for k,v in z.items()}
        o['m']=M.measure(seg,z['p'],z['t0'],z['dur']);o['ap']=M.apertures(seg,z['p'],z['t0'],z['dur'])
        p,D=z['p'],z['dur'];a=4.2083*p**(2/3)
        o['rho_central']=round(float((p/np.pi/D)**3/ (4.2083**3*p**2)),3); o['rho_star']=round(mass/rad**3,3)
    out.append(o);print(json.dumps(o,default=lambda v:float(v)),flush=True)
