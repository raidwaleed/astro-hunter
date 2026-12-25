import pandas as pd,numpy as np,os
pd.set_option('display.width',260); pd.set_option('display.max_rows',400)
c=pd.read_csv('cands2.csv'); nb=pd.read_csv('nb.csv').sort_values('angular_distance').drop_duplicates('dr3_source_id')
c=c.merge(nb[['dr3_source_id','dr4_source_id']],left_on='gaia_dr3_source_id',right_on='dr3_source_id',how='left')
g=pd.read_csv('g4.csv'); c=c.merge(g[['source_id','ruwe','bp_rp','radial_velocity','radial_velocity_error','rv_nb_transits','rv_assumed_sb2','parallax','parallax_error']],left_on='dr4_source_id',right_on='source_id',how='left')
for n in ['orb','orbs','rvso','eb']:
    if not os.path.exists(n+'.csv') or os.path.getsize(n+'.csv')<5: c[n]=0; continue
    x=pd.read_csv(n+'.csv')
    if n=='orb': c=c.merge(x.sort_values('significance').drop_duplicates('source_id',keep='last')[['source_id','solution_type','period','semi_amplitude_primary','eccentricity','mass_function']].rename(columns={'source_id':'s2'}),left_on='dr4_source_id',right_on='s2',how='left')
    if n=='eb': c=c.merge(x[['source_id','frequency']].assign(Peb=1/x.frequency).drop(columns='frequency').rename(columns={'source_id':'s3'}),left_on='dr4_source_id',right_on='s3',how='left')
    c[n]=c.dr4_source_id.isin(x.source_id).astype(int)
c.to_csv('cj.csv',index=False)
print('with DR4 orbit',c.orb.sum(),'rvs orbit',c.rvso.sum(),'eb',c.eb.sum(),'any',((c.orb+c.rvso+c.eb+c.orbs)>0).sum(),'of',len(c))
S=['sdss_id','n','dv','sig','g_mag','T','blogg','MG','R','pq','ebv','Pmin','m2min','ruwe','radial_velocity_error','rv_assumed_sb2','solution_type','period','semi_amplitude_primary','Peb','rvso']
u=c[(c['T']<6400)&(c.pq>5)&(c.R>1.6)].sort_values('m2min',ascending=False); print('GIANTS/SUBGIANTS',len(u)); print(u[S].head(45).round(2).to_string())
