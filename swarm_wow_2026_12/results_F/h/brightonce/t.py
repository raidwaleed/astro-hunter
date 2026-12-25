import sys; sys.path.insert(0,'/home/user/astro-hunter/swarm_wow_2026_12'); from tools import *
d=pd.read_csv('q_dip.csv'); t=time.time()
b=epoch(d.source_id[:20].tolist()); print(len(b),b[:2],time.time()-t)
open('ep_test.bin','wb').write(b)
import zipfile
z=zipfile.ZipFile(io.BytesIO(b)); print(z.namelist()[:3]); x=z.read(z.namelist()[0]); print(x[:1500].decode())
