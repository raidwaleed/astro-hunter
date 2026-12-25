import pandas as pd,numpy as np,pickle
q=pd.read_csv('mrs_gaia.csv',dtype={'source_id':'float64'});V=pickle.load(open('mrs_v.pkl','rb'))
q['sG']=q.radial_velocity_error*np.sqrt(2*q.rv_nb_transits/np.pi)
q['rat']=q.sG/q.sd
known=q[q.sol.notna()|q.lia_p.notna()]
print('all',len(q),'sG measured',q.sG.notna().sum(),'ratio>0.5',(q.rat>.5).sum(),'known nss',len(known),'known ratio>0.5',(known.rat>.5).sum())
s=q[(q.rat>.5)&(q.dv2>40)&(q.n16>=2)&(q.max6.fillna(0)<0.4*q.dv2)&(q.max16<0.8*q.dv2)&(q.n6>=1)]
s=s.sort_values('dv2',ascending=False);print(len(s),'unlisted',(s.sol.isna()&s.lia_p.isna()).sum())
u=s[s.sol.isna()&s.lia_p.isna()]
print(u[['uid','dr4_source_id','teff','logg','feh','nn','dv','dv2','n6','max6','phot_g_mean_mag','bp_rp','parallax','sd','sG','phot_variable_best_class']].round(2).to_string(index=False))
u.to_csv('slow_unlisted.csv',index=False)
for r in u.head(14).itertuples():
    t,v,d=V[r.uid];k=np.round(t-0.17).astype(int);print(r.uid,r.dr4_source_id,[(int(x-58000),round(float(np.median(v[k==x])),1)) for x in np.unique(k)])
