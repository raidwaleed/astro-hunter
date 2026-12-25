import pandas as pd;pd.set_option('display.width',230)
v=pd.read_csv('vet.csv').drop_duplicates('num'); r=pd.read_csv('cand.csv')[['num','g1','gb','nb','ind']]; v=v.merge(r,on='num',how='left')
v['win']=v.b1-v.low_noalias; s=v[(v.win<-1.5)&(v.b1<v['half']-3)].sort_values('b1'); print(len(v),'vetted'); print(s.drop(columns=['st']).to_string(index=False))
