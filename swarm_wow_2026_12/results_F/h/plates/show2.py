import pandas as pd,sys
pd.set_option('display.width',250,'display.max_columns',50,'display.max_colwidth',28)
d=pd.concat([pd.read_csv(f) for f in sys.argv[1:]])
d=d[d.kind=='T'];dn=d.type.astype(str).str.contains(r'^(?:DN|UG|N$|Na|Nb|NC|NR|NA|NB|RCB|EXOR)')
c=['id','name','type','src','stdmag','vmag','ngood','base','rms','e_sc','e_k','e_all','e_ser','e_y0','e_y1','e_amp','e_min','e_off','e_nother']
x=d[~dn&d.e_sc.notna()].sort_values('e_sc',ascending=False);print(x[c].round(2).to_string())
c=['id','name','type','src','stdmag','vmag','ngood','med','rms','l_y','l_dm','l_z','l_nA','l_nB','l_sc']
print(d[~dn&(d.l_dm.abs()>.6)&(d.l_z>1.4)].sort_values('l_sc',ascending=False)[c].head(60).round(2).to_string())
