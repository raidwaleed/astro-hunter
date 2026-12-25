from ps2 import *; import glob
S=pd.read_csv('sample.csv').set_index('source_id'); c=0;tot=0;k=0
o=pd.read_parquet('obs_s03.parquet')
for sid,g in o.groupby('source_id'):
    k+=1; p=prep(g)
    if len(p)<25: continue
    p=clip(p); tot+=1
    w,A,y=ortho(p); rms=np.sqrt((w*y*y).sum()); em=np.sqrt((w*p.err.values**2).sum())
    c+= not(rms<0.08 or rms<1.8*em)
print(k,tot,c)
