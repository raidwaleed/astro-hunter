import sys,io,numpy as np,pandas as pd; sys.path.insert(0,'/home/user/astro-hunter/swarm_wow_2026_12'); import tools
d=pd.read_csv(io.BytesIO(tools.epoch([1734533812483812736]))); y=2010+d.g_obs_time/365.25; d['y']=y
m=pd.to_numeric(d.g_mag,errors='coerce'); x=pd.DataFrame(dict(y=y,m=m)).dropna(); x=x[abs(x.m-x.m.median())<.05]; x.to_csv('out/gaia20.csv',index=False); print(len(x), np.polyfit(x.y,x.m,1))
