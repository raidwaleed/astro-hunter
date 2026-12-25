import sys; sys.path.insert(0,'/home/user/astro-hunter/swarm_wow_2026_12')
from tools import *
def t(ra,de,r=6/3600):
    return tap('noirlab',f"select t.ra,t.dec,t.type,mag_g,mag_r,mag_z,shape_r,z_phot_median,z_phot_l95,z_phot_u95,z_spec from ls_dr10.tractor t join ls_dr10.photo_z p on t.ls_id=p.ls_id where t.ra between {ra-r} and {ra+r} and t.dec between {de-r} and {de+r}",budget_s=50)
for a in sys.argv[1:]:
    r,d=map(float,a.split(','))
    try:
        q=t(r,d);q['dx']=(q.ra-r)*3600*np.cos(np.radians(d));q['dy']=(q.dec-d)*3600;print(q.drop(columns=['ra','dec']).round(3).to_string())
    except Exception as e:print('FAILED',str(e)[:300])
