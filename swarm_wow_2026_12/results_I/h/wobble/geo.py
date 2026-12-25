import sys; from conf import *
from astropy.time import Time; from astropy.coordinates import get_body_barycentric; import astropy.units as U
n,P=int(sys.argv[1]),float(sys.argv[2]); o,d=load(n); 
f,c,c0=scan(o,F0=1/P-.003,F1=1/P+.003,os_=30); P=1/f[np.argmin(c)]; y=c-c.min(); sc=c.min()/(len(o['t'])-7); inn=f[y<sc]; print('P %.5f +- %.5f d'%(P,(1/inn.min()-1/inn.max())/2))
c0,c6,c4,x,er=circ(o,P); a,l,b=x[0],x[1],x[2]; pole=np.array([np.cos(b)*np.cos(l),np.cos(b)*np.sin(l),np.sin(b)]); eps=np.radians(23.4393)
ec=np.array([pole[0],pole[1]*np.cos(eps)+pole[2]*np.sin(eps),-pole[1]*np.sin(eps)+pole[2]*np.cos(eps)]); sgn=np.sign(a); print('amp %.2f+-%.2f km; pole eq RA %.0f Dec %.0f; ecl lon %.0f lat %.0f; err(deg) %.0f %.0f'%(abs(a),er[0],np.degrees(np.arctan2(pole[1],pole[0]))%360,np.degrees(np.arcsin(pole[2])),np.degrees(np.arctan2(ec[1],ec[0]))%360,np.degrees(np.arcsin(ec[2])),np.degrees(er[1])*abs(np.cos(b)),np.degrees(er[2])))
D=SB.diameter[n]; 
for rho in (1.3,2.0,2.7,3.5):
    aa=(6.674e-11*rho*1e3*np.pi/6*(D*1e3)**3*(P*86400)**2/39.478)**(1/3)/1e3; k=np.linspace(.02,.6,500); fs=k**2/(1+k**2)-k**3/(1+k**3); i=np.argmin(abs(fs-abs(a)/aa)); print('  rho',rho,'sep %.0f km sep/R1 %.1f'%(aa,2*aa/D),'shift %.3f'%(abs(a)/aa),'size ratio ~%.2f'%k[i] if abs(a)/aa<fs.max() else 'too large')
b_=SB.loc[n]; sb=pd.read_parquet(H+'/../../shared/sbdb.parquet',columns=['pdes','i','om','w']); q=sb[sb.pdes==str(n)].iloc[0]; i,O,w=np.radians([float(q.i),float(q.om),float(q.w)])
for jd in np.arange(2458200,2462200,100):
    M=np.radians((b_.ma+b_.n*(jd-b_.epoch))%360); E=M
    for _ in range(30): E=E-(E-b_.e*np.sin(E)-M)/(1-b_.e*np.cos(E))
    nu=2*np.arctan2(np.sqrt(1+b_.e)*np.sin(E/2),np.sqrt(1-b_.e)*np.cos(E/2)); th=nu+w; v=np.array([np.cos(O)*np.cos(th)-np.sin(O)*np.sin(th)*np.cos(i),np.sin(O)*np.cos(th)+np.cos(O)*np.sin(th)*np.cos(i),np.sin(th)*np.sin(i)])
    el=np.degrees(np.arcsin(-(v@ec))); print(Time(jd,format='jd').iso[:7],'%.0f'%el,end='; ')
print()
