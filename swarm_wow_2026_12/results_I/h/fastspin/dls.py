from dlc import *
s=pd.read_parquet('../../shared/sbdb.parquet',columns=['pdes','H','rot_per']); s=s[s.pdes.str.isdigit()]; s['number_mp']=s.pdes.astype(int)
P=[]
for lo,hi in [(230,260),(260,290),(290,330)]:
    x=gaia(f"select source_id,number_mp,denomination,n_observations,arc_length from gaiadr4.sso_source where spin_period is null and n_observations>={lo} and n_observations<{hi}",big=True); print(lo,len(x),flush=True); P.append(x)
x=pd.concat(P).merge(s,on='number_mp'); L=pd.read_csv('lcdb.csv')
x=x[x.rot_per.isna()&~x.number_mp.isin(L[L.P>0].number_mp)&(x.H>16)]
u=pd.read_csv('unknown.csv'); u=u[u.H>=15.0]
a=pd.concat([u,x])[['source_id','number_mp','denomination','n_observations','H']].drop_duplicates('source_id').sort_values('H',ascending=False); a.to_csv('sample.csv',index=False); print(len(u),len(x),len(a),flush=True)
ids=a.source_id.values
for i in range(0,len(ids),800):
    t=time.time(); o=pull(ids[i:i+800]); o.to_parquet(f'obs_s{i//800:02d}.parquet'); print(i,len(o),time.time()-t,flush=True)
