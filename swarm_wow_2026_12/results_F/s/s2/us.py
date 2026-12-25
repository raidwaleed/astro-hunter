import sys;sys.path.insert(0,'/home/user/astro-hunter/swarm_wow_2026_12')
from tools import *
c=pd.read_csv('comp.csv');c=c[(c.ref=='atlas')];b=pd.read_csv('blue.csv').set_index('source_id')
T=1734533812483812736
c['k']=abs(c.G-14.23)+abs(c.bprp+.344)*3;c=c[c.id!=T].sort_values('k').head(40)
R=[]
for i in [T]+list(c.id):
    o=dict(id=i,G=b.g[i],bprp=b.bp_rp[i],dec=b.dec[i])
    for s in('I/284/out','I/353/gsc242'):
        try:
            t=[l for l in vizier_rows(s,b.ra[i],b.dec[i],3,2).splitlines() if l and l[0]!='#']
            if len(t)>3:
                d={k:v.strip() for k,v in zip(t[0].split('\t'),t[3].split('\t'))}
                for k in('B1mag','B2mag','R1mag','R2mag','OMag','Bjmag','Bmag','gmag'): 
                    if d.get(k): o[s[2:5]+k]=float(d[k])
        except Exception as e: o['err']=repr(e)[:50]
    R.append(o);pd.DataFrame(R).to_csv('usno.csv',index=False)
