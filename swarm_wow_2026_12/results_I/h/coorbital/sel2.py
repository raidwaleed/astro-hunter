import pandas as pd,pyarrow.parquet as pq
W='/tmp/claude-0/s/703135925861/scratchpad/wow'
t=pd.read_parquet(W+'/shared/sbdb.parquet',columns=pq.read_schema(W+'/shared/sbdb.parquet').names)
o=pd.read_parquet('../sel.parquet')
for k,a,l,h in(('V',.72333,.015,.03),('E',1.,.025,.045)):
    s=t[((t.a-a).abs()>l)&((t.a-a).abs()<h)&(t.epoch==2461200.5)].copy();s=s.sample(min(400,len(s)),random_state=1);s['pl']='B'+k;o=pd.concat([o,s]);print(k,len(s))
o.to_parquet('../sel_b.parquet')
