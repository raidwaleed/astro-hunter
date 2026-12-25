import sys,io,zipfile;sys.path.insert(0,'/home/user/astro-hunter/swarm_wow_2026_12')
from tools import *
from astropy.timeseries import LombScargle as LS
b=epoch([4835899632154347520,2121629147470776704,303768056000635776]);open('ep.bin','wb').write(b)
fs={'one':b}
if b[:2]==b'PK':
    z=zipfile.ZipFile(io.BytesIO(b));fs={n:z.read(n) for n in z.namelist()}
for n,x in fs.items():
    d=pd.read_csv(io.BytesIO(x),comment='#');print(n,len(d),list(d.columns)[:40]);d.to_pickle('ep_%s.pkl'%n.replace('/','_')[:40])
