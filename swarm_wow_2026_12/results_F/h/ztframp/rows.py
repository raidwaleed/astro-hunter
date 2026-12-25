import sys; sys.path.insert(0,'/home/user/astro-hunter/swarm_wow_2026_12'); from tools import *
d=pd.read_csv('pre.csv').set_index('source_id')
for s in (506347305284704896,465584286070056192,430940392672798976):
    x=d.loc[s]
    for c in ('B/vsx/vsx','V/165/igapsdr1','II/246/out','II/316/gps6','J/ApJS/249/18','J/AJ/156/241/table4','I/358/varisum','II/328/allwise','B/gcvs/gcvs_cat'):
        try:
            L=[l for l in vizier_rows(c,x.ra,x.dec,2.5).splitlines() if l and l[0]!='#']
            print(s,c,'none' if len(L)<4 else dict(zip([a.strip() for a in L[0].split('\t')],[a.strip() for a in L[3].split('\t')])),flush=True)
        except ArchiveError as e: print(s,c,'FAIL',str(e)[-60:],flush=True)
