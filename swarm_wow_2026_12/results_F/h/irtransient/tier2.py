import pandas as pd,numpy as np
from known import near
r=pd.concat([pd.read_csv('res_s3.csv'),pd.read_csv('res_tapb.csv')]); v=pd.read_csv('v_id.csv',low_memory=False).set_index('id')
x=r[(r.L>=3)&(r.npre>=2)&(r.amp1>.07)&(r.amp2>.1)&(r.c12<.6)&(r.sp1<.5*r.amp1)&(r.sp2<.5*r.amp2)].sort_values('S',ascending=False)
x['known']=[near(a,b) for a,b in zip(x.ra,x.dec)]; x['var']=[(v.vartype.get(i) or '')+' '+str(v.simbad_type.get(i) or '') if i in v.index else '' for i in x.id]
print(len(r),len(x)); print(x[['id','ra','dec','L','i','p','j','n','amp1','amp2','c12','q1','sp1','S','off','mjdp','ok','known','var']].round(3).head(50).to_string())
