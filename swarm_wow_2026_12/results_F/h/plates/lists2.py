import sys;sys.path.insert(0,'/home/user/astro-hunter/swarm_wow_2026_12')
from tools import *
J=[('II/246/x','','skip')]
for t in ['HW*','*WR*','DPV*','INSB*','UXOR*','EP|*','FSCMa*','R','DYPer*','*sdO*','NSIN*','MISC*','*','VAR']: J.append(('B/vsx/vsx',{'Type':'='+t if t in('R','*','VAR') else t,'max':'<14.5'},'v_'+re.sub(r'\W','_',t)))
for src,ex,o in J:
    try:
        b=get('https://vizier.cfa.harvard.edu/viz-bin/asu-tsv',{'-source':src,'-out.max':'20000','-out.add':'_RAJ,_DEJ',**(ex or {})},host='vizier',timeout=60,tries=2).decode('utf8','replace')
        open('w2_'+o+'.tsv','w').write(b);L=[l for l in b.splitlines() if l and l[0]!='#'];print(o,len(L),L[:1],L[3:4],flush=True)
    except Exception as e:print(o,repr(e)[:150],flush=True)
