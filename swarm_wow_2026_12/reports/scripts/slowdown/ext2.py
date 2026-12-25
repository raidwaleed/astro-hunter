import numpy as np,pandas as pd
from astropy.time import Time
src=open('pdot.py').read().split("print('N',len(y)")[0].replace("for _ in range(4):","for _ in range(0):"); exec(src)
z=np.load('pd.npz'); f,fd=float(z['f']),float(z['fd']); s=np.load('s.npy'); span=2741.
g=pd.read_csv('gaia_raw.csv'); L=[]
for b,c in(('G','g'),('BP','bp'),('RP','rp')):
    q=g[[c+'_obs_time',c+'_mag',c+'_flux_over_error']].apply(pd.to_numeric,errors='coerce').dropna(); q.columns=['t','mag','sn']
    L.append(pd.DataFrame(dict(t=Time(q.t.values+55197.0,format='mjd',scale='tcb').tdb.mjd,mag=q.mag.values,e=1.0857/q.sn.values,b=b)))
G=pd.concat(L); P=pd.read_csv('ps1.csv')
# best linear ephemeris from ZTF
gr=np.linspace(-.6,.6,121); fl=f+gr[np.argmin([chi(f+k/span,0,s)[0] for k in gr])]/span
def fund(D,f,fd,col='t',j=None):
    X=D[col].values-T0; m=D.mag.values; bs=sorted(set(D.b)); O=[(D.b.values==b)*1. for b in bs]
    for h in(1,2): O+=[np.cos(2*np.pi*h*X/Po),np.sin(2*np.pi*h*X/Po)]
    ph=2*np.pi*(f*X+.5*fd*X*X); A=np.array(O+[np.cos(ph),np.sin(ph)]); jj=.17 if j is None else j
    for _ in range(4):
        w=1/np.hypot(D.e.values,jj); B=(A*w).T; a,*_=np.linalg.lstsq(B,m*w,rcond=None); r=m-a@A; jj=np.sqrt(max(np.mean(r**2)*len(m)/(len(m)-len(A))-np.mean(D.e**2),1e-4)) if j is None else j
    N=np.linalg.inv(B.T@B); am=np.hypot(a[-1],a[-2]); w=1/np.hypot(D.e.values,jj); 
    B0=(A[:-2]*w).T; a0,*_=np.linalg.lstsq(B0,m*w,rcond=None); d=(((m-a0@A[:-2])*w)**2).sum()-(((m-a@A)*w)**2).sum()
    return np.arctan2(a[-1],a[-2])/2/np.pi%1,np.sqrt((N[-1,-1]+N[-2,-2])/2)/am/2/np.pi,am,d,jj
Z=pd.DataFrame(dict(t=t,mag=y,e=e,b=d.filtercode.values))
p0=fund(Z,f,fd); pl=fund(Z,fl,0); print('ZTF reference phase: spin-down %.3f+-%.3f, constant %.3f+-%.3f'%(p0[0],p0[1],pl[0],pl[1]))
print('dataset                 N   mean yr | predicted by SPIN-DOWN: phase err amp gain | CONSTANT: phase err amp gain')
yr=lambda D:2018+(D.t-58119).mean()/365.25
S=[('Gaia G',G[G.b=='G']),('Gaia BP',G[G.b=='BP']),('Gaia RP',G[G.b=='RP']),('Gaia G <2017.2',G[(G.b=='G')&(G.t<57825)]),('Gaia G >2017.2',G[(G.b=='G')&(G.t>=57825)]),('PanSTARRS (UTC)',P),('PanSTARRS (TAI)',P.assign(t=P.ttai))]
for n,D in S:
    a=fund(D,f,fd); b=fund(D,fl,0); print('%-20s %4d  %.1f | %.3f %.3f %.2f %5.1f | %.3f %.3f %.2f %5.1f'%(n,len(D),yr(D),a[0],a[1],a[2],a[3],b[0],b[1],b[2],b[3]))
# prediction uncertainty: sample (f,fd) from ZTF likelihood
F2=f+np.linspace(-.04,.04,17)/span; D2=fd+np.linspace(-.6,.6,25)/span**2; H=np.array([[chi(a,b,s)[0] for b in D2] for a in F2]); W=np.exp(-.5*(H-H.min())); W/=W.sum()
fbar=(W.sum(1)*F2).sum(); dbar=(W.sum(0)*D2).sum(); sd=np.sqrt((W.sum(0)*(D2-dbar)**2).sum()); print('ZTF only: nudot %.3e +- %.1e'%(dbar/86400**2,sd/86400**2))
for n,X in(('2012.0',55927-T0),('2015.5',57204-T0),('2018',58119-T0)):
    ph=(F2[:,None]-fbar)*X+.5*(D2[None]-dbar)*X*X; m=(W*ph).sum(); print('  predicted phase uncertainty at',n,'%.3f cycles'%np.sqrt((W*(ph-m)**2).sum()))
np.savez('ztfpost.npz',F2=F2,D2=D2,H=H); G.to_csv('gaia.csv',index=False)
