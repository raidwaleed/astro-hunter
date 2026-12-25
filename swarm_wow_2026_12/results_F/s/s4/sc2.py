from remotezip import RemoteZip
import pandas as pd,numpy as np,sys,json,pyarrow.parquet as pq,io
j=json.load(open('z/sc.json')); U={f['key']:f['links']['self'] for f in j['files']}
for k,fl,n,r,d in [('04_03_fields.zip',507,'J0353',58.31558,9.94261),('17_16_fields.zip',533,'J1620',245.03924,12.94648)]:
    k0=k.replace('.zip','')
    with RemoteZip(U[k]) as z: b=z.read(f'Users/danielwarshofsky/Zenodo/{k0}/field_{fl}.parquet')
    t=pq.ParquetFile(io.BytesIO(b)); print(n,t.metadata.num_rows,t.schema.names[:80],flush=True)
    rc=[c for c in t.schema.names if c.lower() in('ra','dec')]
    p=t.read(columns=rc).to_pandas(); m=np.where((abs(p[rc[0]]-r)<.001)&(abs(p[rc[1]]-d)<.001))[0]
    print(len(m))
    if len(m):
        q=t.read().take(m.tolist()).to_pandas()
        for i in range(len(q)): print({a:v for a,v in q.iloc[i].items() if not(isinstance(v,(float,np.floating)) and (np.isnan(v) or (abs(v)<.1 and 'period' not in a.lower())))},flush=True)
