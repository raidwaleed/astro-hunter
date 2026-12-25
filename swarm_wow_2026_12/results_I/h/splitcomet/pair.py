import numpy as np,pandas as pd,sys
mode=sys.argv[1]; TM=float(sys.argv[2]); NN=int(sys.argv[3])
def prep(w):
    z=np.load(f'E_{w}.npz');n=int(z['done']);return z['E'][:n],z['ts'][:n],pd.read_parquet(f'S_{w}.parquet')
Ec,tc,Sc=prep('com')
if mode=='cc': Eb,tb,Sb=Ec,tc,Sc
else: Eb,tb,Sb=prep('ast')
nt=min((tc<=TM).sum(),(tb<=TM).sum());step=1
def vec(E,dO=0):
    q,e,i,om,w=E.T.astype(np.float32);om=om+dO
    h=np.stack([np.sin(i)*np.sin(om),-np.sin(i)*np.cos(om),np.cos(i)],1)
    P=np.stack([np.cos(om)*np.cos(w)-np.sin(om)*np.sin(w)*np.cos(i),np.sin(om)*np.cos(w)+np.cos(om)*np.sin(w)*np.cos(i),np.sin(w)*np.sin(i)],1)
    return q,e,h,P
def run(dO):
    best=np.full((Ec.shape[1],Eb.shape[1]),9,np.float32);wh=np.zeros(best.shape,np.int16);first=None
    for j in range(0,nt,step):
        q1,e1,h1,P1=vec(Ec[j]);q2,e2,h2,P2=vec(Eb[j],dO)
        d2=(q1[:,None]-q2)**2+(e1[:,None]-e2)**2+(2-2*h1@h2.T)+((e1[:,None]+e2)/2)**2*(2-2*P1@P2.T)
        d2=np.where(np.isfinite(d2),d2,81);D=np.sqrt(np.maximum(d2,0));m=D<best;best[m]=D[m];wh[m]=j
    return best,wh
def base(s): return s.strip().split('-')[0].split('/')[0]
bc=Sc.pdes.astype(str).str.replace(r'-[A-Z0-9]+$','',regex=True).to_numpy(dtype=object).astype(str)
# 73P fragments etc have same base
def mask(b):
    if mode=='cc': b[bc[:,None]==bc[None]]=9; b[np.tril_indices(len(b))]=9
    return b
th=[.02,.03,.04,.06,.08,.1,.12,.15]
import os
if len(sys.argv)>5: step=int(sys.argv[5])
B,W=run(0);B=mask(B);real=[int((B<t).sum()) for t in th]
rng=np.random.default_rng(3);N=[]
for k in range(NN):
    n=Eb.shape[1];d=(rng.uniform(15,45,n)*rng.choice([-1,1],n)*np.pi/180).astype(np.float32)
    x,_=run(d);x=mask(x);N.append([(x<t).sum() for t in th])
N=np.array(N);print(mode,Ec.shape,Eb.shape,'tmax',TM);print('th  ',th);print('real',real);print('null',N.mean(0).round(1).tolist(),'max',N.max(0).tolist())
o=np.argsort(B,axis=None)[:int(sys.argv[4])]
for k in o:
    i,j=np.unravel_index(k,B.shape);t=W[i,j];a,b=Ec[t,i],Eb[t,j]
    A=lambda E:round(float(E[0]/(1-E[1])),3)
    u,v=Sc.iloc[i],Sb.iloc[j]
    print(round(float(B[i,j]),4),int(tc[t]),u.full_name.strip(),'|',v.full_name.strip(),'a',A(a),A(b),'q',a[0].round(3),b[0].round(3),'e',a[1].round(3),b[1].round(3),'i',np.degrees(a[2]).round(1),np.degrees(b[2]).round(1),'TJ',u.t_jup,v.t_jup,'arc',u.data_arc,v.data_arc)
