import pandas as pd,numpy as np
from astropy.coordinates import SkyCoord,search_around_sky
import astropy.units as u
b=pd.read_csv('bts.csv',skip_blank_lines=True);print(len(b),b.type.value_counts().head(25).to_dict())
l=pd.read_csv('lenses.csv',low_memory=False)
cb=SkyCoord(b.RA.values,b.Dec.values,unit=('hourangle','deg'));b['ra']=cb.ra.deg;b['dec']=cb.dec.deg;b.to_csv('bts2.csv',index=False)
cl=SkyCoord(l.ra.values*u.deg,l.dec.values*u.deg)
for sh in [0,1/60,-1/60]:
    c=SkyCoord(cl.ra,cl.dec+sh*u.deg)
    i,j,s,_=search_around_sky(cb,c,5*u.arcsec);print('shift',sh,len(set(i)))
    if sh==0:
        m=b.iloc[i].reset_index(drop=True)[['ZTFID','IAUID','peakmag','peakabs','duration','rise','fade','type','redshift']];m['sep']=s.arcsec.round(1)
        for k in ['name','z','typ','grade','ref']: m[k]=l.iloc[j][k].astype(str).str[:28].values
        pd.set_option('display.width',260,'display.max_rows',400,'display.max_columns',30);print(m.to_string());m.to_csv('bts_lens.csv',index=False)
b['pa']=pd.to_numeric(b.peakabs,errors='coerce')
x=b[(b.pa<-20.3)];print(x.type.value_counts());print(x[x.type.isin(['SN Ia','SN II','SN Ib','SN Ic','-','SN Ia-norm','SN IIP','SN Ib/c','SN Ic-BL'])|x.type.isna()][['ZTFID','IAUID','type','redshift','peakmag','pa','rise','fade','ra','dec']].to_string())
