import sys; sys.path.insert(0,'/home/user/astro-hunter/swarm_wow_2026_12'); from tools import *
d=pd.read_csv('pre.csv'); o=[];c=[]
for i in range(0,len(d),250):
    ids=','.join(map(str,d.source_id[i:i+250]))
    for t in ('qso_candidates','galaxy_candidates','vari_yso','science_alerts'):
        x=gaia(f"select source_id from gaiadr4.{t} where source_id in ({ids})"); x['t']=t; o.append(x)
    c.append(gaia(f"select source_id,classifier_name,classifier_best_class_name as best,classifier_best_class_prob as prob from gaiadr4.vari_classifier_result where source_id in ({ids})"))
pd.concat(o).to_csv('lists.csv',index=False); pd.concat(c).to_csv('classres.csv',index=False)
print(pd.concat(o).t.value_counts()); c=pd.concat(c); print(c.groupby('classifier_name').best.value_counts().to_string())
