import sys; sys.path.insert(0,'/home/user/astro-hunter/swarm_wow_2026_12')
from tools import *
import zipfile,io
ids=[1846405001739893376,2058001302926573568,4463278341254993920,5125012679920173952,2405493294227579392,3302538209462061696,3061997947577041536,1824704383125363328,4220524281429040128,1949350621882884224,4565606963576569088]
b=epoch(ids); open('gep.zip','wb').write(b); print(len(b),b[:4])
z=zipfile.ZipFile(io.BytesIO(b)); 
for n in z.namelist()[:12]: print(n,z.getinfo(n).file_size)
print(z.read(z.namelist()[0])[:1200])
