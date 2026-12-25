import pandas as pd,numpy as np,glob
pd.set_option('display.width',280)
a=pd.read_pickle('master.pkl'); a=a[a.GaiaDR3.notna()].drop_duplicates('KIC')
g=pd.concat([pd.read_csv(f) for f in glob.glob('chunks/gs_*.csv')]); g['G3']=g.dr3_source_id.astype(str); g=g.sort_values('angular_distance').drop_duplicates('G3')
o=pd.concat([pd.read_csv(f) for f in glob.glob('chunks/orb_*.csv')]); o['G3']=o.source_id.astype(str)
print('gaia',len(g),'orb rows',len(o),o.solution_type.value_counts().to_dict())
a=a.merge(g.drop(columns=['ra','dec']),left_on='GaiaDR3',right_on='G3',how='left')
b=o.groupby('G3').agg(sols=('solution_type',lambda x:'+'.join(x)),P=('period','median'),e=('eccentricity','median'),K=('semi_amplitude_primary','max'),a0=('semi_major_axis','max'),inc=('inclination','max'),plx_o=('parallax','max'),nP=('period','size'))
a=a.merge(b,left_on='GaiaDR3',right_index=True,how='left'); a['orb']=a.P.notna()
a.to_pickle('pop.pkl')
q=a.Mass.notna()&(a.e_Mass/a.Mass<.12)
A=q&(a.alphaCat=='Arich')
for n,s in dict(Ar_M_lt12=A&(a.Mass<1.2),Ar_M135=A&(a.Mass>1.35),Ar_M150=A&(a.Mass>1.5),Ap=q&(a.alphaCat=='Apoor'),Ap_M135=q&(a.alphaCat=='Apoor')&(a.Mass>1.35)).items():
    x=a[s]; w=x[x.orb]; print(n,len(x),'orb',x.orb.sum(),'%.3f'%x.orb.mean(),'e<.1:',(w.e<.1).sum(),'P700-1500',w.P.between(100,2000).sum(),'vsini>3.5',(x.vsini>3.5).sum(),'vbroad>12',(x.vbroad>12).sum(), 'both',(x.orb&(x.vsini>3.5)).sum())
c=['KIC','EvolSt','G','Mass','e_Mass','rR','[Fe/H]','[a/Fe]','CN','dCN','vsini','vbroad','vbroad_error','cProt','lDP','sols','P','e','K','a0','inc','plx_o','radial_velocity','pap']
a['G']=a.phot_g_mean_mag
print(a.loc[A&(a.Mass>1.3)&(a.orb|(a.vsini>3.5)|((a.vbroad>10)&(a.vbroad>4*a.vbroad_error))),c].round(3).to_string())
