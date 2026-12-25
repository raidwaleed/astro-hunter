import pandas as pd,numpy as np
d=pd.read_csv('stock2.csv'); d['plx']=d.parallax-d.tentative_parallax_bias; d=d[d.plx.notna()]
T=d[d.source_id==465093354131112960].iloc[0]; k=4.74047
# sigma-clipped cluster centre from stars within 1 deg of the core
c=d[np.hypot((d.ra-33.83)*np.cos(np.radians(59.52)),d.dec-59.52)<1.0]; m=np.array([15.9,-13.7]); 
for r in (3,2,1.5,1.5,1.5): 
    s=c[np.hypot(c.pmra-m[0],c.pmdec-m[1])<r]; m=s[['pmra','pmdec']].median().values
rv=s[(s.radial_velocity_error<2)&s.radial_velocity.notna()].radial_velocity; rv=rv[np.abs(rv-rv.median())<5]
plx=s.plx.median(); RV=rv.median(); print('core members',len(s),'pm',m,'plx',round(plx,3),'RV',round(RV,2),'n',len(rv)); ra0,de0=s.ra.median(),s.dec.median()
def basis(ra,de):
    a,b=np.radians(ra),np.radians(de); return np.array([-np.sin(a),np.cos(a),0*a]),np.array([-np.sin(b)*np.cos(a),-np.sin(b)*np.sin(a),np.cos(b)]),np.array([np.cos(b)*np.cos(a),np.cos(b)*np.sin(a),np.sin(b)])
p,q,r=basis(ra0,de0); V=p*k*m[0]/plx+q*k*m[1]/plx+r*RV
def off(x):
    p,q,r=basis(x.ra,x.dec); return k*x.pmra/x.plx-V@p, k*x.pmdec/x.plx-V@q, V@r
o=off(T); print('target tangential offset km/s',np.round(o[:2],2),'predicted RV',round(o[2],2),'published systemic 9.4+-0.4, DR4',T.radial_velocity,T.radial_velocity_error)
xyz=lambda x:1000/x.plx*basis(x.ra,x.dec)[2]; C=1000/plx*r; print('distance from centre pc',round(np.linalg.norm(xyz(T)-C),1),'projected deg',round(np.degrees(np.arccos(basis(T.ra,T.dec)[2]@r)),2))
# how many field stars look this good at the same angular distance, and in shifted velocity space
d['o1'],d['o2'],_=zip(*[off(x) for x in d.itertuples()]); dt=np.hypot(o[0],o[1]); ang=np.hypot((d.ra-T.ra)*np.cos(np.radians(T.dec)),d.dec-T.dec); loc=d[(ang<1)&(np.abs(d.plx-T.plx)<.2)]
R=max(1.5,dt); inn=(np.hypot(loc.o1,loc.o2)<R).sum(); print('local stars',len(loc),'within %.1f km/s'%R,inn); 
print('control rings, same area:',[int((np.hypot(loc.o1-8*np.cos(a),loc.o2-8*np.sin(a))<R).sum()) for a in np.arange(0,2*np.pi,np.pi/4)],[int((np.hypot(loc.o1-15*np.cos(a),loc.o2-15*np.sin(a))<R).sum()) for a in np.arange(0,2*np.pi,np.pi/4)])
mem=d[(np.hypot(d.o1,d.o2)<1.5)&(np.abs(d.plx-plx)<.15)]; MG=lambda x:x.phot_g_mean_mag+5*np.log10(x.plx/100); z=mem[np.abs(mem.bp_rp-T.bp_rp)<.05]; print('members',len(mem),'MG target',round(MG(T),2),'members at same colour',round(MG(z).median(),2),'sd',round(MG(z).std(),2),len(z))
