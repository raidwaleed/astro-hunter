import numpy as np,random,glob,pandas as pd,search
from multiprocessing import Pool
from look1 import gates
random.seed(5); np.random.seed(5)
fs=sorted('lc/'+x.replace('_lc.fits','.npz') for x in open('main.txt').read().split()); fs=random.sample(fs,300)
J=[(f,dep,D,np.random.rand()) for f in fs for dep in(300,600,1200) for D in(5,12)]
def go(a):
    f,dep,D,u=a; z=dict(np.load(f)); t=z['t']; t0=t[int((.05+.9*u)*len(t))]; h=D/48; ing=.1*D/24
    fn=lambda x:1-dep*1e-6*np.clip((h-abs(x-t0))/ing+.0,0,1)
    g,y,ys,S,Dp=search.run(z,fn); z['sap']=z['sap']*fn(t); e=pd.DataFrame(search.events(z,g,y,ys,S,Dp))
    if len(e)==0: return dep,D,0,0
    e['cofrac']=0; G=gates(e).all(axis=1); k=(e.sign>0)&(abs(e.t0-t0)<h)
    return dep,D,int(k.any()),int((k&G).any())
if __name__=='__main__':
    with Pool(2) as p: r=pd.DataFrame(p.map(go,J,chunksize=20),columns='dep dur found passed'.split())
    r.to_csv('injections.csv',index=False);print(r.groupby(['dep','dur']).agg(['mean','sum','size']))
