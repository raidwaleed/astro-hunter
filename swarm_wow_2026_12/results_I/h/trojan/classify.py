import numpy as np,pandas as pd,sys
from integ import *
PL={'J':1,'S':2,'U':3,'N':4}
def load(tag):
    X=np.load(f'scr_{tag}.npy'); d=pd.read_csv(f'scr_{tag}.csv'); return X,d
def bary(X,upto=5):
    m=np.array([MSUN]+MG)[:upto]; return (X[:,:upto]*m[None,:,None]).sum(1)/m.sum(), m.sum()
def lam(X,c,M):
    a,e,i,O,w,Ma=elems(X,c[:,None],M); return a,e,i,O,w,Ma
def gap(phi,nb=72):
    """largest empty arc in deg and centre of the occupied range"""
    p=np.sort(np.mod(phi,2*np.pi)); g=np.diff(np.r_[p,p[0]+2*np.pi]); k=g.argmax()
    return np.degrees(g[k]),np.degrees((p[k]+g[k]/2+np.pi)%(2*np.pi))
def runlen(phi,mingap,step=10):
    """how long (samples from t=0) the angle keeps an empty arc >= mingap deg"""
    n=len(phi); best=0
    lo,hi=0,n
    while hi-lo>step:   # gap shrinks monotonically with window length
        m=(lo+hi+1)//2
        if gap(phi[:m])[0]>=mingap: lo=m
        else: hi=m
    if gap(phi)[0]>=mingap: lo=n
    return lo
