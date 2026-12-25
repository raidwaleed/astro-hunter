# known candidates against what the amount of TESS data would predict
import numpy as np
from astropy.coordinates import SkyCoord,get_constellation
import astropy.units as u
z=np.load('sky/cells.npz');g,ns,K,O,b,be,ra,dec,last=[z[k] for k in('km','ns','cool','ours','b','beta','ra','dec','last')]
edges=[0.5,1.5,2.5,3.5,4.5,5.5,6.5,7.5,8.5,10.5,14.5,20.5,60];k=np.digitize(ns,edges)
f=np.zeros(len(edges)+1)
for j in range(1,len(edges)):
    m=k==j; f[j]=K[m].sum()/max(g[m].sum(),1); print('sectors %4.1f-%4.1f  dwarfs %7d  known %4d  per 10k %.1f'%(edges[j-1],edges[j],g[m].sum(),K[m].sum(),1e4*f[j]))
E=g*f[k]
def r(n,m):
    o,e=K[m].sum(),E[m].sum(); print('%-30s dwarfs %7d sect %4.1f ours %6d known %4d expected %6.1f ratio %.2f +- %.2f'%(n,g[m].sum(),np.average(ns[m],weights=g[m]),O[m].sum(),o,e,o/e,o**.5/e))
ab=abs(b)
for n,m in(('ecliptic',abs(be)<13),('plane <5',ab<5),('plane <10',ab<10),('plane <15',ab<15),('10-20',(ab>=10)&(ab<20)),('20-40',(ab>=20)&(ab<40)),('>40',ab>=40),('N plane <10',(ab<10)&(be>13)),('N plane <15',(ab<15)&(be>13)),('S plane <10',(ab<10)&(be<-13)),('S plane <15',(ab<15)&(be<-13)),('ecl plane <15',(ab<15)&(abs(be)<13)),('N off plane',(ab>=15)&(be>13)),('S off plane',(ab>=15)&(be<-13)),('ecl off plane',(ab>=15)&(abs(be)<13))): r(n,m)
print('--- plane <10 by constellation')
c=get_constellation(SkyCoord(ra*u.deg,dec*u.deg))
for n in sorted(set(c[(ab<15)]),key=lambda n:-g[(c==n)&(ab<15)].sum())[:26]: r(n,(c==n)&(ab<15))
np.savez('sky/adj.npz',E=E,con=c)
