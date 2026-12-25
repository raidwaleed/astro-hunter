import pandas as pd
pd.set_option('display.width',260)
d=pd.read_csv('merged.csv'); print(len(d))
s=d[(d.sig<1500)&(d.orig<0)&(d.snr>1.5)].sort_values('q',ascending=False)
print(s[['name','q','orig','sig','snr','fopen','ng','arc','n','last','code']].to_string())
s=d[(d.sig<40)&(d.orig<12)&(d.snr<=1.5)&(d['last'].astype(str)>'2018')].sort_values('orig')
print(s[['name','q','orig','sig','fopen','ng','arc','n','last','code']].to_string())
x=d[d.codemed.notna()&(d.sig<30)&(d.ng==0)&(d.q>3)]; r=(x.orig-x.codemed); print(len(x),r.describe().round(1).to_dict())
