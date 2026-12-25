import numpy as np,time,sys
src=open('an.py').read(); pre=src[:src.index("r=resid(d,po)")]; exec(pre)
r=resid(d,po); T=np.ptp(r.t); t=r.t.values-r.t.min(); w=1/r.e.values**2; w/=w.sum(); y=r.r.values-np.sum(w*r.r.values); YY=np.sum(w*y*y)
# simple zero-mean power by FFT on a fine time grid (nearest-cell, 16 cells per shortest cycle)
fmax=800; dt=1/(16*fmax); n=2**int(np.ceil(np.log2(4*T/dt))); print('fft size',n,flush=True)
def spec(y):
    g=np.bincount(np.rint(t/dt).astype(int),weights=w*y,minlength=n).astype(np.float32); from scipy import fft; F=fft.rfft(g,workers=2); return 2*np.abs(F)**2/YY
P=spec(y); f=np.arange(len(P))/(n*dt); lo=np.searchsorted(f,20); hi=np.searchsorted(f,fmax); f=f[lo:hi];P=P[lo:hi]; i=P.argmax(); f0=f[i]; print('blind peak P s',86400/f0,'power',P[i].round(3),'nfreq',len(f),'t',round(time.time()-t0),flush=True)
fam=np.array([f0*h+q*1.0027379+k/po+m/29.53 for h in (.5,1,2) for q in range(-8,9) for k in range(-4,5) for m in range(-2,3)])
o=np.argpartition(P,-60000)[-60000:]; o=o[np.argsort(P[o])[::-1]]; fam.sort()
j=np.searchsorted(fam,f[o]).clip(1,len(fam)-1); dd=np.minimum(abs(f[o]-fam[j-1]),abs(f[o]-fam[j])); k=o[dd>0.03]; print('next unrelated',round(86400/f[k[0]],3),P[k[0]].round(3) if len(k) else None,flush=True)
for lab,g in list(r.groupby('filtercode'))+[('half1',r[r.t<r.t.median()]),('half2',r[r.t>=r.t.median()])]:
    ff=np.linspace(f0-1,f0+1,30000); pp=LombScargle(g.t.values,g.r.values,g.e.values).power(ff,method='fast',assume_regular_frequency=True); z=pp.argmax(); print(lab,len(g),'best within 1/d: P s',round(86400/ff[z],4),'power',pp[z].round(3),flush=True)
m=[spec(rng.permutation(y))[lo:hi].max() for _ in range(5)]; print('scrambled max',np.round(m,3)); ph=(r.t*f0)%1; print('profile mmag',[round(1e3*r.r[(ph*10).astype(int)==k].mean()) for k in range(10)],'t',round(time.time()-t0))
