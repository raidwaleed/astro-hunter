import sys,os,time
import pandas as pd,numpy as np
cols={0:'id',1:'jd',3:'iau',4:'code',5:'sol',7:'ra',8:'era',9:'dec',10:'edec',15:'vg',16:'evg',23:'a',25:'e',26:'ee',27:'i',28:'ei',29:'peri',30:'eperi',31:'node',37:'q',38:'eq',49:'tj',57:'elev',63:'lat',65:'lon',67:'hb',73:'he',76:'pk',79:'mass',80:'qc',81:'err',84:'nst',85:'sta'}
# column check done from header count below
y=sys.argv[1]; f=f'gmn/traj_summary_yearly_{y}.txt'
hdr=[l for l in open(f).readlines(20000) if l.startswith('#  Unique')][0].split(';')
names=[h.strip(' #\n') for h in hdr]; print(len(names),{k:names[k] if k<len(names) else None for k in cols})
if len(sys.argv)>2: sys.exit()
out=[]
for c in pd.read_csv(f,sep=';',comment='#',header=None,usecols=sorted(cols),chunksize=100000,skipinitialspace=True,skip_blank_lines=True,engine='c',on_bad_lines='skip'):
    c=c.rename(columns=cols)
    c['id']=c.id.astype(str).str.strip(); c['code']=c.code.astype(str).str.strip(); c['sta']=c.sta.astype(str).str.strip()
    for k in c.columns:
        if k in('id','code','sta'):continue
        c[k]=pd.to_numeric(c[k],errors='coerce'); 
        if k not in('jd',): c[k]=c[k].astype('float32')
    out.append(c)
d=pd.concat(out); print(y,len(d)); d.to_parquet(f'gmn_{y}.parquet')
