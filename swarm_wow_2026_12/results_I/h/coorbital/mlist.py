import numpy as np,pandas as pd,re
from cls2 import classify2
z=np.load('../ts_M_scr.npz');t=pd.read_parquet('../p1_M_scr.parquet').drop(columns=['type','t0','t1','lo','hi','nrev','brack']);y=z['yr'];d=z['d']
t=pd.concat([t,pd.DataFrame([classify2(d[:,j],y,sm=10.) for j in range(d.shape[1])])],axis=1);t.to_parquet('../c_M_scr.parquet');print(len(t),t.type.value_counts().to_dict())
txt=re.sub(r'\s+',' ',open('../dl/2410.20015.txt').read()+' Eureka 2012 YY6 2026 RF64')
kn=set(re.findall(r'(?:19|20)\d\d [A-Z]{2}\d*',txt))
def known(r): return any(k==r.pdes or '('+k+')' in r.full_name for k in kn) or 'Eureka' in r.full_name
t['known']=[known(r) for r in t.itertuples()]
c=t[t.type!='circ'];print('listed',c.known.sum());print(c[c.known][['full_name','type']].values.tolist())
print('listed but circ',t[(t.type=='circ')&t.known].full_name.tolist())
print(c[~c.known].sort_values('sigma_a')[['full_name','type','t0','t1','lo','hi','ncyc','a','e','i','H','condition_code','sigma_a','data_arc','first_obs']].round(6).to_string())
