import sys; from conf import *
n,P=int(sys.argv[1]),float(sys.argv[2]); o,_=load(n); f,c,c0=scan(o,F0=1/P-.003,F1=1/P+.003,os_=30); P=1/f[np.argmin(c)]; t0=o['t'].mean()
a0,a6,a4,x,er=circ(o,P); a,l,b,q=x[:4]; zx=np.array([-np.sin(l),np.cos(l),0]); zy=np.array([-np.sin(b)*np.cos(l),-np.sin(b)*np.sin(l),np.cos(b)]); A=np.cos(q)*zx+np.sin(q)*zy; B=-np.sin(q)*zx+np.cos(q)*zy; pole=np.cross(A,B)
from astropy.time import Time; from astropy.coordinates import get_body_barycentric; import astropy.units as U
z=pd.read_csv(f'dl/fink_{n}.csv'); z.columns=[c.replace('i:','') for c in z.columns]; z=z.sort_values('jd').drop_duplicates('jd'); Z=np.load(f'zt_{n}.npz'); t,r=Z['t'],Z['r']
b_=SB.loc[n]; al,de=np.radians(z.ra.values),np.radians(z.dec.values); u=np.c_[np.cos(de)*np.cos(al),np.cos(de)*np.sin(al),np.sin(de)]; tz=z.jd.values-2455197.5
g=(get_body_barycentric('earth',Time(z.jd.values,format='jd')).xyz.to(U.au).value.T); M=np.radians((b_.ma+b_.n*(z.jd.values-b_.epoch))%360); E=M
for _ in range(30): E=E-(E-b_.e*np.sin(E)-M)/(1-b_.e*np.cos(E))
rr=b_.a*(1-b_.e*np.cos(E)); ug=(u*g).sum(1); D=-ug+np.sqrt(ug**2-(g**2).sum(1)+rr**2); h=g+D[:,None]*u; h/=np.linalg.norm(h,axis=1)[:,None]; tt=tz-0.0057755*D
j=np.searchsorted(tt,t-1e-4); j=np.clip(j,0,len(tt)-1); u,h=u[j],h[j]
ph=2*np.pi*(t-t0)/P; s=A*np.cos(ph)[:,None]+B*np.sin(ph)[:,None]   # unit photocentre dir (secondary if along +)
sepE=np.degrees(np.arccos(np.clip(np.abs((s*u).sum(1)),0,1))); sepS=np.degrees(np.arccos(np.clip(np.abs((s*h).sum(1)),0,1))); near=np.minimum(sepE,sepS); ok=np.isfinite(r)&(np.abs(r)<.45)
print(n,'P',round(P,5),'min |sub-Earth/Sun latitude| on ZTF dates %.0f deg; ZTF points in season (<12 deg): %d'%(np.degrees(np.abs(np.arcsin((u@pole)))).min(),(np.abs(np.degrees(np.arcsin(u@pole)))<12).sum()))
for lim in (6,10,15): 
    q=ok&(near<lim); 
    if q.sum(): print('  within %d deg of conjunction: n %d mean resid %.3f +- %.3f mag (faint = +), max %.3f; rest %.3f rms %.3f'%(lim,q.sum(),r[q].mean(),r[ok].std()/np.sqrt(q.sum()),r[q].max(),r[ok&~q].mean(),r[ok].std()))
now=Time('2026-12-25').jd-2455197.5
print('  next predicted conjunction epochs step P/2; time error from P now %.2f d'%(1.3e-4*(now-t0)/P if n!=6051 else 3.5e-4*(now-t0)/P))
