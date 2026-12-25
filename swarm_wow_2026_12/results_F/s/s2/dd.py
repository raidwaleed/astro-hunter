import sys;sys.path.insert(0,'/home/user/astro-hunter/swarm_wow_2026_12')
from tools import *
m=pd.read_csv('map.csv');ids=','.join(map(str,m.source_id.unique()))
a=gaia(f"select source_id,phot_g_mean_mag as g4,phot_bp_mean_mag as b4,phot_rp_mean_mag as r4 from gaiadr4.gaia_source where source_id in ({ids})")
i3=','.join(map(str,m.dr3_source_id.unique()))
b=gaia(f"select source_id as dr3_source_id,phot_g_mean_mag as g3,phot_bp_mean_mag as b3,phot_rp_mean_mag as r3 from gaiadr3.gaia_source where source_id in ({i3})")
d=m.merge(a,on='source_id').merge(b,on='dr3_source_id')
for k in 'gbr': d['d'+k]=1000*(d[k+'4']-d[k+'3'])
d.to_csv('dr4dr3.csv',index=False);d=d[abs(d.dg)<300]
T=1734533812483812736;t=d[d.source_id==T].iloc[0];c=d[(d.source_id!=T)&(d.g3>13)]
c=c[c.b3-c.r3<0]
for k in('dg','db','dr'): x=c[k];print(k,'target %.1f comps med %.1f sig %.1f N=%d n>=target %d (mmag)'%(t[k],x.median(),1.483*np.median(abs(x-x.median())),len(x),(x>=t[k]).sum()))
print(c.sort_values('dg').tail(6)[['source_id','g3','dg','db','dr']])
