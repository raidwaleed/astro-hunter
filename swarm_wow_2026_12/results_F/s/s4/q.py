import sys,os; sys.path.insert(0,'/home/user/astro-hunter/swarm_wow_2026_12')
os.environ['WOW_WORK']='/tmp/claude-0/s/352139736093/scratchpad/wow/s/s4'
from tools import *
pd.set_option('display.width',250,'display.max_columns',60)
P=dict(J2022=(305.71703,37.73899),J0353=(58.31558,9.94261),J1620=(245.03924,12.94648))
def T(f):
    try: print(f(),flush=True)
    except Exception as e: print('FAILED',repr(e)[:200],flush=True)
for n,(r,d) in P.items():
    print('##',n)
    T(lambda: gaia(f"select source_id,ra,dec,parallax,parallax_error,pmra,pmdec,phot_g_mean_mag,bp_rp,ruwe,ipd_frac_multi_peak from gaiadr4.gaia_source where 1=contains(point('ICRS',ra,dec),circle('ICRS',{r},{d},{8/3600}))").to_string())
    T(lambda: vizier_cone(r,d,3))
