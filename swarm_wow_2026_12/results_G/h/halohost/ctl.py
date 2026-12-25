import pandas as pd,numpy as np
from tess_stars2px import tess_stars2px_function_entry as f
h=pd.read_csv('halo_toi.csv')
h=h[(h.P>0.5)&(h.P<14)&((h.vt>130)|(h.vtot>150))&(h.parallax>8*h.parallax_error)&(h.Tmag<13)&h.rad.notna()&(h.dep>1500)].drop_duplicates('ID').sort_values('Tmag').head(24)
r=f(h.ID.values,h.ra.values,h.dec.values);s=pd.DataFrame(dict(i=r[0],s=r[3]));s=s[(s.s>0)&(s.s<=109)].groupby('i').s.apply(lambda x:sorted(set(x))[-12:])
h['tic']=h.ID;h['sec']=h.ID.map(s);h=h[h.sec.notna()];h['mass']=.8;h.to_pickle('ctl.pkl');print(len(h))
