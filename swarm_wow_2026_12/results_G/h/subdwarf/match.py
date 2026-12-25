import pandas as pd,numpy as np,glob,io
from astropy.coordinates import SkyCoord;import astropy.units as u
def rd(f):
    L=[l.rstrip('\n') for l in open(f) if not l.startswith('#') and l.strip()]
    h=L[0].split('\t');return pd.DataFrame([[c.strip() for c in l.split('\t')] for l in L[3:]],columns=h)
k=rd('dl/known.tsv');c=rd('dl/cand.tsv')
k=k.rename(columns={'GGAIA':'G'});c=c.rename(columns={'Gmag':'G'})
k['known']=1;c['known']=0;c['Name']='';c['SpClass']=''
a=pd.concat([k[['Name','GaiaEDR3','RA_ICRS','DE_ICRS','SpClass','Plx','G','Teff','logg','known']],c[['Name','GaiaEDR3','RA_ICRS','DE_ICRS','SpClass','Plx','G','GMAG','BP-RP','known']]])
for q in['RA_ICRS','DE_ICRS','Plx','G','GMAG','BP-RP']:a[q]=pd.to_numeric(a[q],errors='coerce')
a=a[(a.GaiaEDR3=='')|~a.GaiaEDR3.duplicated()];print(len(k),len(c),len(a))
T=[]
for f in sorted(glob.glob('dl/tl/*')):
    t=pd.read_csv(f,comment='#');t['sec']=int(f[-7:-4]);T.append(t)
T=pd.concat(T);T.columns=[x.strip() for x in T.columns]
S=T.groupby('TICID').agg(Tmag=('Tmag','first'),RA=('RA','first'),Dec=('Dec','first'),secs=('sec',list)).reset_index()
print(len(S),T.sec.max())
i,d,_=SkyCoord(a.RA_ICRS.values*u.deg,a.DE_ICRS.values*u.deg).match_to_catalog_sky(SkyCoord(S.RA.values*u.deg,S.Dec.values*u.deg))
a['sep']=d.arcsec;m=a.sep<4
b=pd.concat([a[m].reset_index(drop=True),S.iloc[i[m]].reset_index(drop=True)],axis=1)
b['dm']=b.Tmag-b.G
b['nsec']=b.secs.map(len);b=b.sort_values('known',ascending=False).drop_duplicates('TICID');b.to_pickle('sample.pkl')
print(b.groupby('known').agg(n=('G','size'),ns=('nsec','sum')));print(b.dm.describe());print(b[abs(b.dm)>1].groupby('known').size())
open('tics.txt','w').write('\n'.join(f'{x:016d}' for x in b.TICID))
