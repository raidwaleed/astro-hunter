from dlc import *
L=pd.read_csv('lcdb.csv'); s=pd.read_parquet('../../shared/sbdb.parquet',columns=['pdes','H']); s=s[s.pdes.str.isdigit()]; s['number_mp']=s.pdes.astype(int)
a=L[L.U.isin(['3','3-'])&(L.P>2.3)&(L.P<30)].merge(s,on='number_mp'); a=a[a.H>13.8].sample(220,random_state=1)
q=gaia(f"select source_id,number_mp,n_observations,spin_period from gaiadr4.sso_source where n_observations>=230 and number_mp in ({','.join(map(str,a.number_mp))})"); q.to_csv('src_ord.csv',index=False)
o=pull(q.source_id); o.to_parquet('obs_ord.parquet'); print(len(q),len(o))
from ps2 import *
q=q.merge(L,on='number_mp').merge(s,on='number_mp').set_index('source_id'); O=[]
for sid,g in o.groupby('source_id'):
    p=prep(g)
    if len(p)<25: continue
    p=clip(p)
    if len(p)<25: continue
    h=q.loc[sid]; f,R,rms=search(p); k=peaks(f,R,2); O.append((h.number_mp,h.H,len(p),rms,h.P,h.A,h.spin_period,48/k[0][0],lp(k[0][1],len(p)),lp(k[1][1],len(p))))
d=pd.DataFrame(O,columns='num H n rms PL A Pdr4 P1 lp1 lp2'.split()); d['ok']=(d.P1/d.PL-1).abs()<.005; d['gap']=d.lp2-d.lp1; d.to_csv('ord.csv',index=False)
print(len(d),'recovered',d.ok.sum(),'gap>3',(d.gap>3).sum(),'ok|gap>3',(d.ok&(d.gap>3)).sum(),'A>0.3:',(d.A>.3).sum(),(d.ok&(d.A>.3)).sum()); b=d[~d.ok&(d.gap>3)]; print((b.P1/b.PL).round(3).tolist()); print('false fast (P1<2.3):',((d.P1<2.3)&(d.gap>3)).sum())
