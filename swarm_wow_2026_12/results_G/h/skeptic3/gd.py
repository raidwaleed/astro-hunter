import sys;sys.path.insert(0,'/home/user/astro-hunter/swarm_wow_2026_12')
from tools import *
D='4772544432132063616,4772544436427055616,4772544436428717952'
def q(s):
    try:
        d=gaia(s)
        for i,r in d.iterrows(): print('--',{k:v for k,v in r.dropna().items() if len(str(v))<60})
        if not len(d): print('empty')
    except Exception as e: print('FAIL',repr(e)[:200])
print('ECL');q("select * from gaiadr4.vari_eclipsing_binary where source_id=1693818007850160896")
c=pd.read_csv('/home/user/astro-hunter/swarm_wow_2026_12/gaia_dr4_schema/columns.csv.gz')
for t in ('nss_resolved_pair','nss_resolved_pair_supp','resolved_pair_orbit','nss_acceleration_astro','nss_multiplicity','optical_pair'):
    cc=c[c.iloc[:,0]=='gaiadr4.'+t].iloc[:,1].tolist(); ids=[x for x in cc if 'source_id' in x]
    print(t,ids); 
    if ids: q(f"select * from gaiadr4.{t} where "+" or ".join(f"{x} in ({D})" for x in ids))
for t in ('ap_rvs','ap_xp'):
    print(t);q(f"select * from gaiadr4.{t} where source_id in ({D},6160666115465003904)")
