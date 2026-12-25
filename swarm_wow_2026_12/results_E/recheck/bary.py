import numpy as np,glob
from astropy.io import fits; from astropy.wcs import WCS; from astropy.time import Time; from astropy.coordinates import SkyCoord,get_body_barycentric; import astropy.units as u
h=fits.open(glob.glob('chandra/acisf11232*')[0]); e=h['EVENTS']; H=e.header; d=e.data; print('TIMESYS',H['TIMESYS'],'MJDREF',H['MJDREF'],'DATE',H['DATE-OBS'])
i=[k for k in range(1,60) if H.get(f'TTYPE{k}','').lower()=='x'][0]; j=i+1
w=WCS(naxis=2); w.wcs.crpix=[H[f'TCRPX{i}'],H[f'TCRPX{j}']]; w.wcs.cdelt=[H[f'TCDLT{i}'],H[f'TCDLT{j}']]; w.wcs.crval=[H[f'TCRVL{i}'],H[f'TCRVL{j}']]; w.wcs.ctype=['RA---TAN','DEC--TAN']
x,y=w.wcs_world2pix([[281.2871,-3.0797]],1)[0]; en=(d['energy']>500)&(d['energy']<8000); s=en&(np.hypot(d['x']-x,d['y']-y)*.492<7); t=np.sort(d['time'][s].astype(float))
o=fits.open('chandra/orbit.fits.gz')[1]; ot=o.data['Time'].astype(float); X=np.c_[[np.interp(t,ot,o.data[c]) for c in 'XYZ']]/299792458.; print('orbit covers',ot[0]<t[0],ot[-1]>t[-1],'orbit unit',o.header.get('TUNIT2'))
T=Time(H['MJDREF']+t/86400,format='mjd',scale='tt'); n=SkyCoord(281.2871*u.deg,-3.0797*u.deg).cartesian.xyz.value
E=get_body_barycentric('earth',T).xyz.to_value(u.m)/299792458.; dt=n@(E+X); tb=t+dt+(T.tdb.mjd-T.tt.mjd)*86400; tb0=tb-tb[0]; print('correction change over obs %.3f s'%(np.ptp(dt)))
def z(t,f,n=1): return sum((np.cos(2*np.pi*k*np.outer(f,t)).sum(1)**2+np.sin(2*np.pi*k*np.outer(f,t)).sum(1)**2) for k in range(1,n+1))*2/len(t)
f=np.linspace(1/8.99,1/8.945,6000); q=z(tb0,f); P=1/f[q.argmax()]; r=np.random.default_rng(2)
ph=(tb0/P)%1; c=np.mean(np.exp(2j*np.pi*ph)); N=len(t); bg=6.2; A=2*abs(c); fs=1-bg/N; sm=np.sinc(H['TIMEDEL']/P); 
bs=[]
for _ in range(400):
    k=r.integers(0,N,N); q2=z(tb0[k],f[::6]); bs.append((1/f[::6][q2.argmax()],2*abs(np.mean(np.exp(2j*np.pi*(tb0[k]/P)))))) 
bs=np.array(bs); print('barycentred P=%.5f +- %.5f s, Z2_1 %.1f'%(P,(np.percentile(bs[:,0],84)-np.percentile(bs[:,0],16))/2,q.max()),'epoch MJD TDB %.6f'%(T.tdb.mjd[0]+dt[0]/86400))
print('first-harmonic amplitude raw %.2f +- %.2f; background-corrected %.2f; also frame-smearing (%.2f) corrected %.2f'%(A,bs[:,1].std(),A/fs,sm,A/fs/sm)); P2=1/(1/H['TIMEDEL']-1/P); s2=np.sinc(H['TIMEDEL']/P2); print('if true period is alias %.3f: smear %.2f, needed amplitude %.2f'%(P2,s2,A/fs/s2))
print('counts/frame %.4f -> pile-up negligible'%(N*H['TIMEDEL']/H['EXPOSURE'])); en_=d['energy'][s]; print('energy quartiles',np.percentile(en_,[10,25,50,75,90]).round())
