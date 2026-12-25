import pandas as pd,numpy as np
d=pd.read_csv('bl.csv').drop_duplicates('source_id');d['MG']=d.m+5*np.log10(d.parallax/100)
d['up']=d.m-d.mn;d['dn']=d.mx-d.m
d['ev']=np.where((d.up>.045)&(d.dn<.5*d.up),'up',np.where((d.dn>.045)&(d.up<.5*d.dn),'dip','both'))
cb=pd.cut(d.bp_rp,[0,.25,.42,.8,1.2]);mb=pd.cut(d.MG,[-3,1.4,2.4,3.3,4.2,8])
print(d.groupby([mb,cb,'ev'],observed=True).size().unstack(fill_value=0).to_string())
s=d[(d.ev!='both')&d.MG.between(1.4,4.6)&d.bp_rp.between(.2,1.1)];print(len(s));s.to_csv('sel.csv',index=False);open('idb.txt','w').write('\n'.join(map(str,s.source_id)))
