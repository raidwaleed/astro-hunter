import pandas as pd,numpy as np
d=pd.read_csv('wd_change.csv',dtype={'gaia_source_id':str})
def base(s):
    s=s.upper().split('+')[0]
    return s
he=lambda s:('B' in base(s) or 'O' in base(s))
d['HeII']=d.wd_subclass.map(he); d['pure']=d.wd_subclass.map(lambda s:{'DA':'H','DAZ':'H'}.get(base(s),'He' if base(s)[1:2] in 'BO' else 'mix' if he(s) else 'cz'))
d=d[d.snrg>8]
out=[]
for u,x in d.groupby('uid'):
    if len(set(x.pure))>1: out.append(x)
o=pd.concat(out);print(o.uid.nunique(),len(o));o.to_csv('wd_sel.csv',index=False)
