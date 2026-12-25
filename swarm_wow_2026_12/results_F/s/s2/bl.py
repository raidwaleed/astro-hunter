import pandas as pd
rows=[]
for l in open('hsd.tsv'):
    p=l.rstrip('\n').split('\t')
    try: rows.append((int(p[0]),*[float(x) if x.strip() else None for x in p[1:6]]))
    except Exception: pass
b=pd.DataFrame(rows,columns=['source_id','ra','dec','g','bp_rp','plx']).drop_duplicates('source_id');b.to_csv('blue.csv',index=False);print(len(b));print(b[(b.ra-313.254).abs()<.01])
