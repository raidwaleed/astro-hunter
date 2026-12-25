import numpy as np,sys
z=np.load('ps_2442382.npz'); f,S=z['f'],z['S']; df=f[1]
nm=220.5
# Dnu + eps from l=0,2: maximise smoothed ladder
def sm(x,w): n=max(1,int(round(w/df))); n+=1-n%2; return np.convolve(x,np.ones(n)/n,'same')
s1=sm(S,0.15); best=[]
for d in np.arange(15.2,17,.01):
    for e in np.arange(0,1,.01):
        n=np.arange(np.ceil(165/d-e),np.floor(275/d-e)+1); n0=nm/d-e; v=(n+e+0.004*(n-n0)**2)*d; w=np.exp(-(v-nm)**2/2/22**2)
        d02=.13*d; best.append(((w*(np.interp(v,f,s1)+.8*np.interp(v-d02,f,s1))).sum()/w.sum(),d,e))
best.sort(reverse=True); print('Dnu fits',[tuple(np.round(b,3)) for b in best[:4]])
_,D,E=best[0]
np.save('dn.npy',[D,E])
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
g=(f>150)&(f<290); fig,ax=plt.subplots(8,1,figsize=(15,18)); s2=sm(S,.03)
for i,a in enumerate(ax):
    n0=np.floor(nm/D-E)-4+i; lo=(n0+E-.35)*D; h=(f>lo)&(f<lo+D); a.plot((f[h]-lo)/D-.35,s2[h],lw=.6); a.set_title(f'{lo:.1f}',fontsize=7)
plt.tight_layout(); plt.savefig('ech.png',dpi=65)
