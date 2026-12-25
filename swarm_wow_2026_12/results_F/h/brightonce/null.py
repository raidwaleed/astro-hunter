import sys; sys.path.insert(0,'/home/user/astro-hunter/swarm_wow_2026_12'); from tools import *
e=pd.read_csv('ev2.csv'); k=e[(e.amp>6*e.s)&(e.nlow<=1)&(e.fill>.8)&(e.dur<900)&(e.visits>=2)&(e.abp>1.05*e.arp)]
ids=k.source_id.drop_duplicates().tolist()
g=pd.concat([gaia("select source_id,ra,dec,parallax,bp_rp from gaiadr4.gaia_source where source_id in ("+','.join(map(str,ids[i:i+150]))+")") for i in range(0,len(ids),150)])
k=k.merge(g,on='source_id'); k['MG']=k.G+5*np.log10(k.parallax.clip(lower=.01)/100)
b=k[k.bp_rp.between(.42,.80)&k.MG.between(2.4,3.3)]
print('all BP>RP one-run events',k.ev.value_counts().to_dict(),'in F box',b.ev.value_counts().to_dict())
print(b[['source_id','ev','ra','dec','G','bp_rp','MG','amp','visits','mjd0','dur','ag','abp','arp']].round(3).to_string()); b.to_csv('fbox.csv',index=False)
