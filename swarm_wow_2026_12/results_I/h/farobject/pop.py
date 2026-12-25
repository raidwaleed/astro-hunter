from bary import *
c=['full_name','pdes','class','epoch','e','a','q','i','om','w','tp','H','condition_code','data_arc','first_obs','last_obs','n_obs_used','sigma_a','sigma_e','two_body','spkid']
d=pd.read_parquet('../../shared/sbdb.parquet',columns=c)
d=d[(d.q>28)&(d.e<1)].reset_index(drop=True)
out=np.zeros((len(d),7))
for ep,g in d.groupby('epoch'):
    s,sv=sunbary(ep);r,v=el2rv(g.q.values,g.e.values,*np.radians(g[['i','om','w']].values.T),ep-g.tp.values)
    out[g.index]=np.array(rv2el(r+s[:,None],v+sv[:,None])).T
for j,n in enumerate(['ab','eb','qb','ib','omb','wb','r']):d[n]=out[:,j]
d['varpi']=(d.omb+d.wb)%360
d.to_parquet('tno.parquet');print(len(d));print((d.epoch.value_counts()).head())
pd.set_option('display.width',220)
s=['pdes','ab','qb','ib','omb','wb','varpi','r','H','condition_code','data_arc','first_obs','last_obs','n_obs_used','sigma_a']
def sh(m,t):
    print('##',t,m.sum());print(d[m][s].sort_values('qb',ascending=False).head(75).round(2).to_string(index=False))
ok=(d.data_arc>300)&(d.sigma_a/d.a<.1)
sh(ok&(d.ab>50)&(d.qb>42),'detached')
sh(ok&(d.ab>150)&(d.qb<=42),'extreme')
sh(ok&(d.ib>50),'highi')
