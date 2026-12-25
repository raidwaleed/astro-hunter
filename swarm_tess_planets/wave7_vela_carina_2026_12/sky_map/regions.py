import numpy as np,pandas as pd,sys
from astropy_healpix import HEALPix
from astropy.coordinates import SkyCoord,BarycentricMeanEcliptic,Angle
import astropy.units as u
H9=512;N=16
# Gaia K/M dwarfs -> nested nside16 (level 4)
a=pd.read_csv('sky/gaia_h6.csv');f=pd.read_csv('sky/gaia_h5fix.csv')
part=a.h6//(2**18*12//24)               # level-9 pixel -> one of 24 parts
a=a[~part.isin([6,7,14,20])]
g=np.bincount(a.h6//4**5,weights=a.n,minlength=3072)+np.bincount(f.h5//4,weights=f.n,minlength=3072)
print('K/M dwarfs all sky',int(g.sum()))
Hn=HEALPix(nside=N,order='nested',frame='icrs');Hr=HEALPix(nside=N,order='ring',frame='icrs')
c=Hn.healpix_to_skycoord(np.arange(3072));lam=c.transform_to(BarycentricMeanEcliptic());beta=lam.lat.deg;b=c.galactic.b.deg
z=np.load('sky/stars.npz')
lo,la=Hr.healpix_to_lonlat(np.arange(3072));r2n=Hn.lonlat_to_healpix(lo,la)
per=np.zeros((105,3072));per[:,r2n]=z['per']
nsec=(per>per.max(0)*0.25)                  # a sector "covers" a cell when it holds a fair share of the cell's stars
ns=nsec.sum(0); last=np.where(ns>0,105-np.argmax(nsec[::-1],0),0)
def cell(ra,de): return Hn.lonlat_to_healpix(ra*u.deg,de*u.deg)
t=pd.read_csv('cat/toi.csv',low_memory=False);k=pd.read_csv('cat/ctoi.csv',low_memory=False)
t['ra'],t['de']=Angle(t.RA.values,unit='hourangle').deg,Angle(t['Dec'].values,unit='deg').deg;k['ra'],k['de']=k.RA.astype(float),k['Dec'].astype(float)
print([x for x in t.columns if 'Stellar' in x][:8]);print([x for x in k.columns if 'Stellar' in x][:8])
X=[]
for d in(t,k): X.append(pd.DataFrame(dict(tic=pd.to_numeric(d['TIC ID'],errors='coerce'),ra=d.ra,de=d.de,T=pd.to_numeric(d['TESS Mag'],errors='coerce'),teff=pd.to_numeric(d[[x for x in d.columns if 'Stellar Eff Temp' in x or 'Stellar Teff' in x or 'Teff' in x][0]],errors='coerce'),R=pd.to_numeric(d[[x for x in d.columns if 'Stellar Radius' in x][0]],errors='coerce'))))
q=pd.concat(X).dropna(subset=['tic','ra','de']).drop_duplicates('tic');cool=q[(q.teff<4650)&(q.R<0.85)&q['T'].between(9,14)]
Q=np.bincount(cell(q.ra.values,q.de.values),minlength=3072);K=np.bincount(cell(cool.ra.values,cool.de.values),minlength=3072)
s=pd.read_csv('/home/user/astro-hunter/swarm_tess_planets/wave6_hunt_2026_12/searched_stars.csv.gz',usecols=['tic']);i=np.searchsorted(z['tic'],s.tic.values);O=np.bincount(r2n[z['cell'][i]],minlength=3072);print('ours',O.sum(),'claims all/cool',Q.sum(),K.sum())
np.savez('sky/cells.npz',km=g,ns=ns,last=last,claims=Q,cool=K,ours=O,ra=c.ra.deg,dec=c.dec.deg,beta=beta,b=b,l=c.galactic.l.deg,lam=lam.lon.deg)
reg=[('ecliptic band |beta|<13',abs(beta)<13),('N 13-35',(beta>=13)&(beta<35)),('N 35-65',(beta>=35)&(beta<65)),('N pole >65',beta>=65),('S 13-35',(beta<=-13)&(beta>-35)),('S 35-65',(beta<=-35)&(beta>-65)),('S pole',beta<=-65),('Gal plane |b|<10',abs(b)<10),('plane+N',(abs(b)<10)&(beta>13)),('plane+S',(abs(b)<10)&(beta<-13)),('plane+ecl',(abs(b)<10)&(abs(beta)<13)),('ecl off-plane',(abs(b)>=10)&(abs(beta)<13)),('our cells',O>0)]
print('%-24s %6s %8s %6s %6s %8s %7s %6s'%('region','sky%','K/M','sect','last','ours','claims','per10k'))
for n,m in reg: print('%-24s %6.1f %8d %6.1f %6d %8d %7d %6.1f'%(n,100*m.mean(),g[m].sum(),np.average(ns[m],weights=g[m]),np.median(last[m]),O[m].sum(),K[m].sum(),1e4*K[m].sum()/g[m].sum()))
m=np.ones(3072,bool);print('all',g.sum(),K.sum(),1e4*K.sum()/g.sum());print('uncovered cells',(ns==0).sum(),'K/M in them',g[ns==0].sum(),'1-2 sectors',g[(ns>0)&(ns<3)].sum())
