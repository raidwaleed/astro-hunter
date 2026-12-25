import pandas as pd,sys
pd.set_option('display.width',250,'display.max_columns',50,'display.max_colwidth',26)
d=pd.read_csv(sys.argv[1]);n=int(sys.argv[2])
c=['id','name','type','stdmag','ngood','base','rms','e_sc','e_k','e_all','e_ser','e_y0','e_y1','e_amp','e_min','e_off','e_nother']
for k,m in(('T',n),('N',12)): print(d[(d.kind==k)&d.e_sc.notna()].sort_values('e_sc',ascending=False)[c].head(m).round(2).to_string())
c=['id','name','type','stdmag','ngood','med','rms','l_y','l_dm','l_z','l_nA','l_nB','l_sc']
for k,m in(('T',n//2),('N',12)): print(d[(d.kind==k)].sort_values('l_sc',ascending=False)[c].head(m).round(2).to_string())

c=['id','name','type','stdmag','color','vmag','ngood','med','rms','cdm','cz']
for k,m in(('T',n//2),('N',12)):
    x=d[(d.kind==k)&(d.ngood>=8)&(d.cz>3)&(d.cdm.abs()>.6)];x=x.assign(a=x.cdm.abs()*x.cz);print(len(x),x.sort_values('a',ascending=False)[c].head(m).round(2).to_string())
