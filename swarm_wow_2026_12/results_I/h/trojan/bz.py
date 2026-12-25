import os,requests
from classify import *
from clones import clones
ep,S,_=clones('514107',2)
for lab,dt,T,n in (('ias',None,3000,300),('whf',.12,3000,300),('whf',.03,3000,300)):
    sim,sun=base(ep); X,w=run([s+sun for s in S[:1]],sim,T,n,dt=dt)
    a,e,i,O,w_,Ma=elems(X,X[:,[0]],MSUN); L=(O+w_+Ma)[:,1]; ph=Ma[:,5]-w_[:,5]+O[:,5]-L
    print(lab,dt,'gap',gap(ph),np.round(np.degrees(ph[::12])%360).astype(int),np.round(a[::25,5],2))
