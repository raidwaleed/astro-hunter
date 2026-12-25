import sys;sys.path.insert(0,'.');sys.path.insert(0,'/home/user/astro-hunter/swarm_wow_2026_12')
from dasch import *
from score import good
import json,concurrent.futures as cf
def go(name,ra,dec,mag):
    c=cat(ra,dec,900);c['sep']=np.hypot(c.dra_asec,c.ddec_asec);print('==',name);print(c[c.sep<40][['ref_text','stdmag','color','sep','pm_ra_masyr','pm_dec_masyr']].to_string())
    q=c[(c.sep>40)&(abs(c.stdmag-mag)<.5)].sort_values('sep').head(25)
    def f(r):
        d=frame(call('lightcurve',dict(refcat='apass',gsc_bin_index=int(r.gsc_bin_index),ref_number=int(r.ref_number))));d=good(d[d.magcal_magdep.notna()])
        y=1900+(d.date_jd-2415020.5)/365.25
        m=d.magcal_magdep-r.stdmag
        return [r.stdmag,r.color]+[m[(y>=a)&(y<b)].median() for a,b in ((1885,1911),(1911,1930),(1930,1940),(1940,1946),(1946,1955))]+[len(d)]
    with cf.ThreadPoolExecutor(4) as ex: R=list(ex.map(f,[r for _,r in q.iterrows()]))
    x=pd.DataFrame(R,columns=['mag','col','d<1911','d11-30','d30-40','d40-46','d46-55','n']);x.to_csv('neigh_'+name+'.csv',index=False)
    print(x.describe().loc[['50%','std','min','max']].round(2).to_string())
for a in [('sdB',313.254334,4.176389,13.4),('K216',251.204385,-28.067969,14.3),('I08005',120.669624,-24.078502,14.5),('I13313',203.655879,-58.892329,15),('LMC',72.960276,-75.059797,14.3)]: go(*a)
