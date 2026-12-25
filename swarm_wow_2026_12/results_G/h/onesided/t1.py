import pandas as pd,time
from core import *
i=pd.read_csv('idx.csv');i=i[~i.file.str.contains('fast')]
C={'HD74423':(355151781,1.5813),'COCam':(160268882,1.2709927),'T63328020':(63328020,1.1057),'T184743498':(184743498,1.053),'T435850195':(435850195,1.36716)}
for n,(t,P) in C.items():
    x=i[i.tic==t]; print(n,t,len(x),x.sector.tolist())
    for q in x.file.tolist()[:3]:
        a=time.time();b=fetch(q);c=time.time();T_,y,h=load(b);T_,r,P1=clean(T_,y,P);pk,T,s=peaks(T_,r,P1);S,m,p,pr=pval(pk,1/P1,T)
        print(' ',h['teff'],round(P1,4),len(pk),'S',round(S,1),m,'p',round(p,4),'dl',round(c-a,1),'cpu',round(time.time()-c,1));print('   ',[(round(u[0],3),round(u[1]*1e3,2),round(u[2],1)) for u in pk[:8]],pr[:4])
