import sys; sys.path.insert(0,'/home/user/astro-hunter/swarm_wow_2026_12')
from tools import *
import numpy as np, traceback
from concurrent.futures import ThreadPoolExecutor
SC=lambda G: 0.022 if G<17 else 0.022*10**(0.17*(G-17))
def f(a):
    G0,st=a; G1=G0+0.5; s=SC(G0+0.25)
    pmin=100*10**(-0.2*(G0-1.6))   # M_G > ~2 floor; colour-dependent cut client-side
    base=f"from gaiadr4.gaia_source g {'join gaiadr4.vari_short_timescale v on v.source_id=g.source_id' if st else ''} where g.phot_g_mean_mag>={G0} and g.phot_g_mean_mag<{G1} and g.dec>-28 and g.parallax>{pmin:.4f} and g.parallax_over_error>4 and g.bp_rp<0.7"
    if not st: base+=f" and g.phot_g_mean_flux_over_error*g.phot_g_mean_flux_over_error<{1/s**2:.1f}*g.phot_g_n_obs"
    try:
        d=gaia("select g.source_id,g.ra,g.dec,g.parallax,g.parallax_over_error as poe,g.phot_g_mean_mag as gmag,g.bp_rp,g.ruwe,g.phot_g_mean_flux_over_error as fluxsnr,g.phot_g_n_obs as ngobs"+(",v.frequency,v.amplitude_estimate as amp,v.mean_of_fov_abbe_values as abbe " if st else " ")+base,big=True,budget_s=500)
        d['st']=st; print(a,len(d),flush=True); return d
    except Exception as e: print(a,'FAIL',str(e)[:140],"...",str(e)[-150:],flush=True); return None
bins=[(g,0) for g in np.arange(16,20.5,0.5)]+[(g,1) for g in np.arange(14,20.5,0.5)]+[(g,0) for g in (15.5,15,14.5,14)]
with ThreadPoolExecutor(3) as p: L=[x for x in p.map(f,bins) if x is not None]
d=pd.concat(L); d['MG']=d.gmag+5*np.log10(d.parallax/100)
d.to_csv('sel_raw.csv',index=False); print('DONE',d.shape)
