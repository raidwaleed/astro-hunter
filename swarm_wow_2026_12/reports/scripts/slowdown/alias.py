import numpy as np
src=open('pdot.py').read().split("print('N',len(y)")[0].replace("for _ in range(4):","for _ in range(0):"); exec(src)
z=np.load('pd.npz'); f,fd=float(z['f']),float(z['fd']); s=np.load('s.npy'); span=2741.
b=chi(f,fd,s)[0]; print('best',round(b))
# aliases: +-1 sidereal/solar day, yearly, orbital sidebands, half and double period
for nm,df in [('+1/sid d',1.0027379),('-1/sid d',-1.0027379),('+1/d',1.),('-1/d',-1.),('+2/sid',2.0054758),('-2/sid',-2.0054758),('+orb',1/Po),('-orb',-1/Po),('+1/yr',1/365.25),('-1/yr',-1/365.25)]:
    v=min((chi(f+df+a/span,fd+c/span**2,s,side=False)[0],a,c) for a in np.linspace(-1,1,9) for c in (-3,-1.5,0,1.5,3)); print(nm,'chi2 %.0f'%v[0],v[1:])
print('same simple model at best: %.0f'%chi(f,fd,s,side=False)[0])
