import pandas as pd,numpy as np
from scipy.optimize import least_squares
p=pd.read_csv('ps1_lead.csv');p=p[p.psfFlux>0];p['m']=8.9-2.5*np.log10(p.psfFlux);p['f']=p.filterID.map(dict(zip(range(1,6),'grizy')))
z=pd.read_csv('ztf_lead.csv');z['f']=z.filt.str[1]
pts=[]
for f in 'gri':
  a=p[(p.f==f)&(p.obsTime>56000)];
  for d,g in a.groupby(a.obsTime.round(0)): pts.append((f,g.obsTime.mean(),g.m.mean(),'ps1'))
  b=z[z.f==f];
  for d,g in b.groupby((b.mjd//90)):
    if len(g)>=3: pts.append((f,g.mjd.mean(),g.mag.median(),'ztf'))
d=pd.DataFrame(pts,columns='f t m src'.split());d.to_csv('binned.csv',index=False)
print(d[d.src=='ps1'].to_string())
qui={'r':(21.17,.2),'i':(19.91,.05),'g':(23.0,.5)}  # IGAPS r Vega->PS1 approx +0.1; g guess
qui['r']=(21.35,.2)
F=lambda m:10**(-.4*(m-20))
for f in 'gri':
  q=d[d.f==f];t=q.t.values;m=q.m.values
  print('==',f,'points',len(q))
  for sub in (0,1):
    fl=F(m)-(F(qui[f][0]) if sub else 0);mm=20-2.5*np.log10(np.clip(fl,1e-3,None))
    for t0 in (55910,55960,56030,56100,56150,56172):
      x=np.log10(t-t0);c=np.polyfit(x,mm,1);rl=np.std(mm-np.polyval(c,x))
      print('sub' if sub else 'raw',t0,'dm/dlogt %.2f'%c[0],'rms %.3f'%rl,end=' | ')
    x=(t-56000)/365.25;c=np.polyfit(x,mm,1);print('\n   linear mag/yr %.3f rms %.3f'%(c[0],np.std(mm-np.polyval(c,x))), 'sub' if sub else 'raw')
