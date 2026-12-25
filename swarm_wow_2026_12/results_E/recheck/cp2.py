import sys; sys.path.insert(0,'/home/user/astro-hunter/swarm_wow_2026_12')
from tools import *
ra,de=281.2871,-3.0797
for s,r in (('II/316',5),('IX/70',8),('IX/69',15),('II/246',5)):
    t=vizier_rows(s,ra,de,r); print(s,'\n'.join(l[:400] for l in t.splitlines() if l and l[0]!='#'))
print(sum(1 for _ in [0]))
try:
    b=get('https://www.atnf.csiro.au/research/pulsar/psrcat/downloads/psrcat_pkg.tar.gz',timeout=60,tries=2)
    import tarfile; z=tarfile.open(fileobj=io.BytesIO(b)); m=[n for n in z.getnames() if n.endswith('psrcat.db')][0]; db=z.extractfile(m).read().decode('latin1'); n=0
    from astropy.coordinates import Angle
    for rec in db.split('@---'):
        g=dict((l.split()[0],l.split()[1]) for l in rec.splitlines() if len(l.split())>1 and l[0]!='#')
        n+='PSRJ' in g
        if 'RAJ' in g and 'DECJ' in g and g['RAJ'].startswith('18:4'):
            a=Angle(g['RAJ'],'hourangle').deg; d=Angle(g['DECJ'],'deg').deg; s=np.hypot(a-ra,d-de)*60
            if s<25: print('ATNF',g.get('PSRJ'),'P',g.get('P0') or 1/float(g['F0']),'sep arcmin',round(s,1))
    print('ATNF records',n)
except Exception as e: print('ATNF FAILED',repr(e)[:200])
