import pandas as pd,glob
from astropy.coordinates import SkyCoord,search_around_sky
import astropy.units as u
def rd(f):
    L=[l.split('\t') for l in open(f) if l.strip() and l[0]!='#']
    if len(L)<4: return None
    h=[x.strip() for x in L[0]];d=pd.DataFrame([[x.strip() for x in l] for l in L[3:]],columns=h)
    return d[pd.to_numeric(d._RAJ2000,errors='coerce').notna()]
R=[]
for f in sorted(glob.glob('w2_*.tsv'),key=lambda f:('w2_v__.' in f,f)):
    o=f[3:-4];d=rd(f)
    if d is None: print(o,'empty');continue
    if o=='cspn': n,t,m=d.OName+'|'+d.PNG,'CSPN'+d.Group,d.Gmag
    elif o=='hsd': n,t,m=d.Name,'HSD '+d.SpClass,d.GGAIA
    elif o=='pagb': n,t,m='IRAS/2M '+d['2MASS'],'PAGB '+d.Class,d.Jmag
    else: n,t,m=d.Name,d.Type,d['max']
    m=pd.to_numeric(m,errors='coerce')
    x=pd.DataFrame(dict(name=n,ra=d._RAJ2000.astype(float),dec=d._DEJ2000.astype(float),type=t,mag=m,src=o))
    if o=='cspn': x=x[x.mag<17]
    if o=='hsd': x=x[x.mag<15.3]
    if o=='pagb': x=x[x.mag<14]
    if o=='v_CWB_': continue
    if o in('v__','v_VAR','v_MISC_') : x=x.sample(min(len(x),1500),random_state=2)
    R.append(x);print(o,len(x))
a=pd.concat(R,ignore_index=True)
w=pd.read_csv('targets.csv')
c=SkyCoord(a.ra.values*u.deg,a.dec.values*u.deg);cw=SkyCoord(w.ra.values*u.deg,w.dec.values*u.deg)
i,j,_,_=search_around_sky(c,c,5*u.arcsec);k,_,_,_=search_around_sky(c,cw,5*u.arcsec)
a=a.drop(index=list(set(j[i<j])|set(k))).sample(frac=1,random_state=3).reset_index(drop=True);a.index+=10000
print(len(a));a.to_csv('targets2.csv')
