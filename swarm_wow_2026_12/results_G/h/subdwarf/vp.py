import pandas as pd
b=pd.read_pickle('sample.pkl');R=[]
for l in open('dl/vsx.txt'):
    c=l.rstrip('\n').split('\t')
    if len(c)==10 and c[2].strip().isdigit():R.append(c)
v=pd.DataFrame(R,columns=['q','r','oid','vname','vtype','max','min','vper','ra','de'])
key={f'{r:.6f} {d:+.6f}':t for r,d,t in zip(b.RA_ICRS,b.DE_ICRS,b.TICID)}
v['tic']=v.q.str.strip().map(key);print(len(v),v.tic.isna().sum());v=v.dropna(subset=['tic']).sort_values('r').drop_duplicates('tic')
for c in v:v[c]=v[c].astype(str).str.strip()
v['tic']=v.tic.astype(float).astype(int);v.to_pickle('vsx.pkl');print(v.vtype.value_counts().head(25))
