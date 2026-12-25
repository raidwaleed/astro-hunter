# search local paper texts/tables + VizieR cones
import re,glob,sys
sys.path.insert(0,'/home/user/astro-hunter/swarm_wow_2026_12'); from tools import *
pat=re.compile(r'(J?130617|J1306\+53|2447040|J172005|J1720\+53|2455498|J103942|J1039-00|PGC ?31715|196\.57[34]|260\.02[12]|159\.92[89])')
for f in glob.glob('../../h/irtransient/papers/*')+glob.glob('../../h/irtransient/full*'):
    t=open(f,errors='ignore').read()
    for m in pat.finditer(t): print(f.split('/')[-1],t[max(0,m.start()-60):m.end()+100].replace('\n',' '))
P={'P2447040':(196.57399,53.65201),'P2455498':(260.0219,53.9508),'P31715':(159.9288,-0.7079)}
for n,(a,d) in P.items():
    try:
        r=vizier_cone(a,d,4); print(n,len(r)); [print('   ',k,str(v)[:100]) for k,v in r.items() if k.startswith('J/')]
    except Exception as e: print(n,'FAIL',str(e)[:200])
    sys.stdout.flush()
