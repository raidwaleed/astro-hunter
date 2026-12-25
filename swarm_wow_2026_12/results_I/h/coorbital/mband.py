import pandas as pd,pyarrow.parquet as pq
W='/tmp/claude-0/s/703135925861/scratchpad/wow'
t=pd.read_parquet(W+'/shared/sbdb.parquet',columns=pq.read_schema(W+'/shared/sbdb.parquet').names)
s=t[((t.a-1.52368).abs()>.03)&((t.a-1.52368).abs()<.05)&(t.epoch==2461200.5)];s=s.sample(400,random_state=1).copy();s['pl']='BM'
o=pd.read_parquet('../sel_b.parquet');pd.concat([o[o.pl!='BM'],s]).to_parquet('../sel_b.parquet')
s=open('mscreen.py').read().replace("'scr','0'","'band','0'");open('mscreen_band.py','w').write(s)
