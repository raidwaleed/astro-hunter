import sys; sys.path.insert(0,'/home/user/astro-hunter/swarm_wow_2026_12'); from tools import *
Q=[('L4gal',33.83208,-22.61510),('P2447040',196.57399,53.65201),('P2455498',260.0219,53.9508),('P31715',159.9288,-0.7079)]
for n,a,d in Q:
    try: print(n,tap('noirlab',f"select targetid,mean_fiber_ra,mean_fiber_dec,z,zwarn,spectype,survey,program,healpix from desi_dr1.zpix where 't'=q3c_radial_query(mean_fiber_ra,mean_fiber_dec,{a},{d},0.0028)",budget_s=40).to_string(),flush=True)
    except Exception as e: print(n,'DESI FAIL',str(e)[:150],flush=True)
a,d=33.83208,-22.6151
try: print(tap('ned',f"select * from NEDTAP.objdir where contains(point('ICRS',ra,dec),circle('ICRS',{a},{d},0.004))=1",budget_s=40).T.to_string()[:2500])
except Exception as e: print('ned',str(e)[:200])
