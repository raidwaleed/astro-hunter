# does the gap survive if sectors that the official lists have hardly processed yet (97+) are not counted?
import numpy as np
z=np.load('sky/cells.npz');s=np.load('sky/stars.npz')
from astropy_healpix import HEALPix
Hr=HEALPix(nside=16,order='ring');Hn=HEALPix(nside=16,order='nested');lo,la=Hr.healpix_to_lonlat(np.arange(3072));r2n=Hn.lonlat_to_healpix(lo,la)
per=np.zeros((105,3072));per[:,r2n]=s['per'];mx=per.max(0)
g,K,b,l,be=[z[k] for k in('km','cool','b','l','beta')];ab=abs(b)
R={'Cen-Sco-Lup-Ara plane (l300-350)':(ab<15)&(l>=300)&(l<350),'Sgr-Oph-Sct (l350-40)':(ab<15)&((l>=350)|(l<40)),'Vela-Carina (l260-300)':(ab<15)&(l>=260)&(l<300),'Cygnus side (l60-140)':(ab<15)&(l>=60)&(l<140),'Per-Aur-Ori (l140-220)':(ab<15)&(l>=140)&(l<220),'plane <15':ab<15,'15-30':(ab>=15)&(ab<30),'>30':ab>=30}
for top in(105,96,86):
    ns=(per[:top]>mx*.25).sum(0);ed=[.5,1.5,2.5,3.5,4.5,5.5,6.5,7.5,8.5,10.5,14.5,20.5,60];k=np.digitize(ns,ed);f=np.array([K[k==j].sum()/max(g[k==j].sum(),1) for j in range(len(ed)+1)]);E=g*f[k]
    print('sectors to',top);[print('   %-36s dwarfs %6d known %3d expected %5.1f ratio %.2f'%(n,g[m].sum(),K[m].sum(),E[m].sum(),K[m].sum()/E[m].sum())) for n,m in R.items()]
