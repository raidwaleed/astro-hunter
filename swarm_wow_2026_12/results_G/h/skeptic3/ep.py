import sys;sys.path.insert(0,'/home/user/astro-hunter/swarm_wow_2026_12')
from tools import *
b=epoch([4772544432132063616,4772544436427055616,4772544436428717952,4772544225974050688,4772544436428717184,1693818007850160896])
open('ep.zip','wb').write(b);print(len(b),b[:4])
import zipfile
if b[:2]==b'PK':
    z=zipfile.ZipFile('ep.zip')
    for n in z.namelist(): d=pd.read_csv(io.BytesIO(z.read(n)));print(n,len(d),list(d.columns)[:40])
