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

if len(sys.argv)>5: step=int(sys.argv[5])
def rows(ia,dO,ib=None):
    # min D over time for selected A rows vs all of population B, with node offsets dO on B
    best=np.full((len(ia),Eb.shape[1]),9,np.float32)
    for j in range(0,nt,step):
        q1,e1,h1,P1=vec(Ec[j][ia]);q2,e2,h2,P2=vec(Eb[j],dO)
        d2=(q1[:,None]-q2)**2+(e1[:,None]-e2)**2+(2-2*h1@h2.T)+((e1[:,None]+e2)/2)**2*(2-2*P1@P2.T)
        D=np.sqrt(np.maximum(np.where(np.isfinite(d2),d2,81),0));np.minimum(best,D,out=best)
    return best
ia=np.arange(Ec.shape[1]) if mode=='ca' else np.where(~Sc.full_name.str.contains('1993 F2|3-[A-Z]|Murakami-',regex=True))[0]
R=rows(ia,0)
bb=bc if mode=='cc' else np.array(['x']*Eb.shape[1])
R[bc[ia][:,None]==bb[None]]=9
nm=Sb.full_name.str.strip().values
bad=np.array(['1993 F2' in x for x in nm]);R[:,bad]=9
nn=R.argmin(1);Dn=R.min(1);rng=np.random.default_rng(5)
K=int(sys.argv[3]);pool=[]
for k in range(K):
    n=Eb.shape[1];d=(rng.uniform(12,60,n)*rng.choice([-1,1],n)*np.pi/180).astype(np.float32)
    x=rows(ia,d);x[bc[ia][:,None]==bb[None]]=9;x[:,bad]=9
    pool.append(np.sort(x,axis=1)[:,:12])
pool=np.sort(np.concatenate(pool,1),1)
# expected neighbours inside Dn: direct count if >=3 else extrapolate D^4 from 5th nearest
cnt=(pool<Dn[:,None]).sum(1);ext=5*(Dn/pool[:,4])**4
nl=np.where(cnt>=5,cnt,ext)/K
o=np.argsort(nl)
print(mode,'rows',len(ia),'expected # with n<x equals rows*x');
for x in [1e-4,3e-4,1e-3,3e-3,1e-2,3e-2,.1]: print(x,(nl<x).sum(),len(ia)*x)
for k in o[:45]:
    v=Sb.iloc[nn[k]];u=Sc.iloc[ia[k]]
    print('%.1e'%nl[k],round(float(Dn[k]),4),u.full_name.strip(),'|',v.full_name.strip(),'q',round(u.q,3),round(v.q,3),'e',round(u.e,3),round(v.e,3),'i',round(u.i,1),round(v.i,1),'om',round(u.om,1),round(v.om,1),'w',round(u.w,1),round(v.w,1),'TJ',u.t_jup,v.t_jup,'cc',u.condition_code,v.condition_code)
