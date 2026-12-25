from lib import *
import sys, pandas as pd
from astropy.time import Time
rows=[]
for l in open('dl/mpc/CometEls.txt'):
    try:
        y,m,dd=int(l[14:18]),int(l[19:21]),float(l[22:29]); tp=Time(dict(year=y,month=m,day=int(dd)),format='ymdhms').jd+dd-int(dd)
        q,e,w,O,i=[float(l[a:b]) for a,b in((30,39),(41,49),(51,59),(61,69),(71,79))]
        E=l[81:89]; ep=Time(f'{E[:4]}-{E[4:6]}-{E[6:]}').jd
    except Exception as x: continue
    al=(1-e)/q
    if al>1.5e-3: continue
    yy,t=go([e,q,tp,O,w,i],ep,[0]*3+[G0,4.6142,2.15,5.093,2.808,0]); rows.append((l[102:158].strip(),l[:12].strip(),e,q,al*1e6,invA(yy)*1e6))
d=pd.DataFrame(rows,columns='name num e q helio orig'.split()).sort_values('orig'); d.to_csv('mpc.csv',index=False)
print(len(d),(d.e>1).sum(),(d.orig<0).sum()); print(d.head(40).to_string())
