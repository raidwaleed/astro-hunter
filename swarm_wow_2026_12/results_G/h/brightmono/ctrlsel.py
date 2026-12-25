import pandas as pd
c=pd.read_csv('controls.csv'); a=pd.read_csv('allspoc.csv')
a=a[a.tic.isin(c.tic)]; a['st']=pd.to_datetime(a.file.str[4:17],format='%Y%j%H%M%S').map(lambda x:x.to_julian_date())-2457000
r=[]
for x in c.itertuples():
    k=a[(a.tic==x.tic)&(a.st<x.t0-1)&(a.st+27.5>x.t0)]
    if len(k): r.append((x.tic,x.toi,x.tmag,x.dep,x.dur,x.t0,x.per,k.file.iloc[0]))
r=pd.DataFrame(r,columns='tic toi tmag dep dur t0 per file'.split());r.to_csv('ctrl_use.csv',index=False);open('ctrl_use.txt','w').write('\n'.join(r.file));print(len(r))
