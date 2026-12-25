import sys;sys.path.insert(0,'/home/user/astro-hunter/swarm_wow_2026_12')
from tools import *
r=epoch([1734533812483812736,6033785806546839936,5698817012142459136])
print(type(r)); 
if isinstance(r,dict):
    for k,v in r.items(): print(k); v.to_csv(f'epoch_{re.sub(chr(92)+"W","_",str(k))}.csv',index=False);print(v.shape,list(v.columns)[:30])
else: r.to_csv('epoch.csv',index=False);print(r.shape,list(r.columns))
