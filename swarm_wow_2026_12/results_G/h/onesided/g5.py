import os,sys
os.environ['WOW_WORK']='/tmp/claude-0/s/552795760201/scratchpad/wow'
sys.path.insert(0,'/home/user/astro-hunter/swarm_wow_2026_12')
from tools import *
from concurrent.futures import ThreadPoolExecutor
def f(a):
    n,q=a
    try: return n,gaia(q,budget_s=75).to_string()
    except Exception as e: return n,'FAIL '+repr(e)[:150]
def v(s):
    try:
        L=[l for l in vizier_rows(s,300.516395,39.765652,4,3).splitlines() if l and l[0]!='#'];return s,' | '.join(x[:170] for x in L[3:5]) if len(L)>3 else 'none'
    except Exception as e: return s,'FAIL '+repr(e)[:80]
Q=[('ids',"select dr3_source_id,source_id,magnitude_difference from gaiadr4.dr3_neighbourhood where dr3_source_id in (2182552919272908416,444210776459268736,1312077947328500224,2074200137178444544)"),
('nb',"select source_id,phot_g_mean_mag as g,distance(point(300.516395,39.765652),point(ra,dec))*3600 as sep from gaiadr3.gaia_source where 1=contains(point(ra,dec),circle(300.516395,39.765652,0.0167)) and phot_g_mean_mag<15 order by sep")]
with ThreadPoolExecutor(4) as p:
    H=[p.submit(f,q) for q in Q]+[p.submit(v,s) for s in ('B/vsx/vsx','B/mk/mktypes')]
    for h in H: print(*h.result(),flush=True)
