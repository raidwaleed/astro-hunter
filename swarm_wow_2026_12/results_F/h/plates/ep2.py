import sys;sys.path.insert(0,'/home/user/astro-hunter/swarm_wow_2026_12')
from tools import *
import zipfile
r=epoch([1734533812483812736,6033785806546839936,5698817012142459136]);print(r[:60])
fs=[('x',r)]
if r[:2]==b'PK': z=zipfile.ZipFile(io.BytesIO(r));fs=[(n,z.read(n)) for n in z.namelist()]
for n,b in fs:
    d=pd.read_csv(io.BytesIO(b),low_memory=False,comment='#');print(n,d.shape,list(d.columns)[:40]);d.to_csv('epoch_'+re.sub(r'\W','_',n)[-60:]+'.csv',index=False)
    print(d.head(2).T.to_string()[:2500])
