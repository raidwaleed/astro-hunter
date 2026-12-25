import pandas as pd
from sdx import sx
b=pd.read_csv('bts2.csv');n,m=sx(b);m.to_csv('bts_sdss.csv',index=False);print(n,m.ZTFID.nunique())
