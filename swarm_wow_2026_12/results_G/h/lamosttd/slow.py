import pickle,numpy as np,pandas as pd
D=pd.read_csv('mrs_sum.csv.gz');V=pickle.load(open('mrs_v.pkl','rb'))
g=pd.read_csv('gx_src.csv');n=pd.read_csv('gx_nss.csv');l=pd.read_csv('gx_lia.csv');m=pd.read_csv('gx_map.csv')
q=D[(D.nn>=7)&(D.dv>45)].merge(m[['dr3_source_id','dr4_source_id']],left_on='gp',right_on='dr3_source_id',how='left')
R=[]
for r in q.itertuples():
    t,v,d=V[r.uid];k=np.round(t-0.17).astype(int);u=np.unique(k);T=np.array([t[k==x].mean() for x in u]);M=np.array([np.median(v[k==x]) for x in u])
    i=abs(M-np.median(M)).argmax();dv2=np.ptp(np.delete(M,i))
    dT=abs(T[:,None]-T)[np.triu_indices(len(T),1)];dM=abs(M[:,None]-M)[np.triu_indices(len(T),1)]
    a=dT<6;b=dT<16
    R.append((dv2,a.sum(),np.median(dM[a]) if a.any() else np.nan,dM[a].max() if a.any() else np.nan,b.sum(),dM[b].max() if b.any() else np.nan))
q[['dv2','n6','med6','max6','n16','max16']]=R
q=q.merge(g[['source_id','phot_g_mean_mag','bp_rp','parallax','parallax_error','ruwe','radial_velocity','radial_velocity_error','rv_nb_transits','phot_variable_best_class','vbroad']],left_on='dr4_source_id',right_on='source_id',how='left')
p=n.sort_values('period').groupby('source_id').agg(sol=('solution_type',lambda x:'/'.join(x)),P=('period','first'),Kg=('semi_amplitude_primary','max'),eg=('eccentricity','first'),fmg=('mass_function','max')).reset_index()
q=q.merge(p,on='source_id',how='left').merge(l,on='source_id',how='left');q.to_csv('mrs_gaia.csv',index=False)
s=q[(q.dv2>45)&(q.n6>=2)&(q.max6<0.35*q.dv2)]
print(len(q),len(s),'with nss',s.sol.notna().sum(),'lia',s.lia_p.notna().sum())
s=s.sort_values('dv2',ascending=False)
print(s[['uid','source_id','ra','dec','nn','teff','logg','feh','dv','dv2','n6','max6','phot_g_mean_mag','ruwe','radial_velocity_error','rv_nb_transits','phot_variable_best_class','sol','P','Kg','eg','fmg','lia_p','lia_k']].round(2).head(75).to_string(index=False))
