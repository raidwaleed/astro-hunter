import pandas as pd,numpy as np,re
s=pd.read_parquet('../../shared/sbdb.parquet',columns=['pdes','H','rot_per','diameter','albedo','class'])
s=s[s.pdes.str.isdigit()]; s['number_mp']=s.pdes.astype(int)
L=[]
hdr=None
for l in open('dl/lcdb/lc_summary_pub.txt',encoding='latin1'):
    if l.startswith('NUMBER'): hdr=l
    if re.match(r'^\s{0,7}\d+\s',l[:9]):
        i=hdr.index('PERIOD'); 
        try: P=float(l[i-1:i+13])
        except: P=np.nan
        j=hdr.index('AMAX'); k=hdr.index(' U ')
        try:A=float(l[j-1:j+4])
        except:A=np.nan
        L.append((int(l[:8]),P,A,l[k:k+4].strip()))
L=pd.DataFrame(L,columns=['number_mp','P','A','U']); L.to_csv('lcdb.csv',index=False); print(len(L),L.U.value_counts().head(8).to_dict())
n=pd.read_csv('null.csv').merge(s,on='number_mp').merge(L,on='number_mp',how='left')
print(len(n), n.H.describe())
un=n[n.rot_per.isna()&n.P.isna()]; print('no period',len(un)); print(np.histogram(un.H,[0,11,12,13,14,14.5,15,15.5,16,17,18,30]))
un.to_csv('unknown.csv',index=False)
f=L[(L.P<2.3)&L.number_mp.isin(s.number_mp)&L.U.str.startswith(('2','3'))].merge(s,on='number_mp'); print('LCDB fast',len(f)); f.to_csv('lcdbfast.csv',index=False); print(f[f.H<18][['number_mp','H','P','A','U']].sort_values('H').to_string())
