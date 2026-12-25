import pandas as pd,numpy as np,sys
d=pd.concat([pd.read_csv(f'res{i}.csv') for i in (0,1)]); d['P']=48/d.f1; d['gap']=d.lp2-d.lp1
z=d.lpnull.dropna(); print(len(d),'null n',len(z),'min',z.min(), 'pct1',z.quantile(.01))
pd.set_option('display.width',220)
g=d[(d.gap>3)&(d.lp1<-9)]; print('strong unique',len(g),'P<2.3:',(g.P<2.3).sum(),'P<2.5',(g.P<2.5).sum())
x=d[(d.P<2.6)&(d.gap>(float(sys.argv[1]) if len(sys.argv)>1 else 1.5))&(d.lp1<-7)].sort_values('gap',ascending=False)
print(x.head(30)[['num','H','n','rms','err','P','f1','r1','r2','lp1','gap']].round(4).to_string())
