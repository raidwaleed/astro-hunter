"""Largest companion on the transit orbit that Gaia DR4's radial-velocity scatter still allows."""
import numpy as np
rng=np.random.default_rng(3);P,Ms=3.233186,.49;obs,n=2.150099,34
L=np.load('likers.npy');s=L[:,0]*np.sqrt(L[:,1]*2/np.pi)      # per-visit noise of like stars
s=s[s<np.percentile(s,90)]                                     # drop likely binaries
N=40000;o={}
def K(m):q=m*9.543e-4;return 212.9*q*(P**(-1/3))*(Ms+q)**(-2/3)
for m in (5,10,15,20,25,30,40,50,60,80,100,150,200):
    sg=rng.choice(s,N)[:,None];v=rng.normal(size=(N,n))*sg+K(m)*np.sin(rng.uniform(0,2*np.pi,(N,n)))
    e=np.sqrt(np.pi/2)*v.std(1,ddof=1)/np.sqrt(n);o[m]=(e<=obs).mean();print(f'{m} MJup K {K(m):.1f} km/s: P(scatter as small as seen) {o[m]:.4f}')
