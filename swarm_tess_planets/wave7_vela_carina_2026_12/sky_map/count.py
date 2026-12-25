# star counts per sky cell from every QLP sector list
import pandas as pd,numpy as np,glob
from concurrent.futures import ProcessPoolExecutor as P
from astropy_healpix import HEALPix
import astropy.units as u
H=HEALPix(nside=16,order='ring')
def one(s):
    d=pd.read_csv(f'tl/s{s:04d}.csv',names=['tic','ra','dec'],skiprows=1,dtype={'tic':np.int64})
    c=H.lonlat_to_healpix(d.ra.values*u.deg,d.dec.values*u.deg).astype(np.int16)
    return s,d.tic.values,c
if __name__=='__main__':
    T=[];C=[];S=[];per={}
    with P(4) as p:
        for s,t,c in p.map(one,range(1,106)):
            T.append(t);C.append(c);S.append(np.full(len(t),s,np.int16));per[s]=np.bincount(c,minlength=3072)
    T=np.concatenate(T);C=np.concatenate(C);S=np.concatenate(S);print('rows',len(T))
    o=np.argsort(T,kind='stable');T,C,S=T[o],C[o],S[o]
    i=np.flatnonzero(np.r_[True,T[1:]!=T[:-1]]);n=np.diff(np.r_[i,len(T)])
    last=np.maximum.reduceat(S,i);first=np.minimum.reduceat(S,i)
    print('unique stars',len(i)); np.savez('sky/stars.npz',tic=T[i],cell=C[i],n=n.astype(np.int16),last=last,first=first,per=np.array([per[s] for s in range(1,106)]))
