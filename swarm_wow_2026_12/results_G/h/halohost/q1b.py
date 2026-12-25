import sys;sys.path.insert(0,'/home/user/astro-hunter/swarm_wow_2026_12')
from tools import *
from concurrent.futures import ThreadPoolExecutor
C="source_id,ra,dec,parallax,parallax_error,pmra,pmdec,ruwe,phot_g_mean_mag as g,bp_rp,teff,logg,mh,radial_velocity as rv,radial_velocity_error as erv,ipd_frac_multi_peak as mp,vbroad"
# split sky by source_id
N=60; top=12*2**59
import os
def f(i):
    lo,hi=i*top//N,(i+1)*top//N
    n=f'h_{i:02d}.csv'
    if os.path.exists(n): return
    t=time.time()
    q=f"""select {C} from gaiadr4.gaia_source where source_id between {lo} and {hi-1} and phot_g_mean_mag<13.2 and parallax>1.5 and parallax_error<0.05*parallax
     and phot_g_mean_mag+5*log10(parallax)-10 between 2.8 and 9.5 and (pmra*pmra+pmdec*pmdec>870*parallax*parallax or (mh<-0.9 and pmra*pmra+pmdec*pmdec>160*parallax*parallax))"""
    d=gaia(q,big=True,budget_s=400) ; d.to_csv(n,index=False); print(n,len(d),round(time.time()-t),flush=True)
with ThreadPoolExecutor(3) as e: list(e.map(f,[i for i in range(N) if i//5 in (3,7,9,10,11)]))
