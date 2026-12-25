import pandas as pd,cProfile,pstats,time
from core import *
i=pd.read_csv('idx.csv');i=i[~i.file.str.contains('fast')]
B=[(fetch(i[i.tic==t].file.tolist()[-1]),P) for t,P in ((435850195,1.36716),(355151781,1.58))]
def go():
    for b,P in B:
        a=time.time();t,y,h=load(b);t,r,P=clean(t,y,P);pk,T,s=peaks(t,r,P);S,m,p,pr=pval(pk,1/P,T);print(len(pk),S,m,p,time.time()-a)
cProfile.run('go()','pf');pstats.Stats('pf').sort_stats('tottime').print_stats(9)
