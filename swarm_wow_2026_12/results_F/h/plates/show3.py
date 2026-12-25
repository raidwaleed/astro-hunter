import pandas as pd
pd.set_option('display.width',250,'display.max_columns',50,'display.max_colwidth',32)
d=pd.read_csv('all.csv');c=['id','name','type','ra','dec','stdmag','color','vmag','ngood','med','rms','cdm','cz']
dn=d.type.astype(str).str.contains(r'^(?:DN|UG)')
for k,m in(('T',70),('N',15)):
    q=d[(d.kind==k)&(d.ngood>=8)&(d.cz>3)&(d.cdm.abs()>.6)&~dn&d.color.between(-.5,3)&(d.sep<2.5 if k=='T' else True)&(d.stdmag.between(8,15.5))]
    print(k,((d.kind==k)&(d.ngood>=8)).sum(),len(q));print(q.assign(a=q.cdm.abs()*q.cz).sort_values('a',ascending=False)[c].head(m).round(3).to_string())
