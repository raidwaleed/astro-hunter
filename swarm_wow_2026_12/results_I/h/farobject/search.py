import sys,numpy as np
from fit import *
ext=sys.argv[1];z=np.load(f'stk_{ext}.npz');SN=np.minimum(z['SN'].astype('f4'),5);W=z['W'];wt=z['wt']/z['wt'].max();tm=z['tm'];night=z['night'];ra1,d0,PX,c0=[float(z[k]) for k in('ra1','d0','PX','c0')]
f=fit(load('2026 DE92'));X=cl(f,300,infl=False);O,tt=obspos(tm,'W84');P=np.array([np.array(predict(x,f['ep'],O,tt)) for x in X])
nom=P[0];K=len(tm);ny,nx=SN.shape[1:]
s0=(P[:,0,0]-nom[0,0])*c0*3600
kx=np.array([np.polyfit(s0,((P[:,0,j]-P[:,0,0])-(nom[0,j]-nom[0,0]))*c0*3600,1)[0] for j in range(K)]);ky=np.array([np.polyfit(s0,(P[:,1,j]-nom[1,j])*3600,1)[0] for j in range(K)])
def scan(sgnx=1,sgny=1,rot=0.,thr=5.):
    mx=(nom[0]-nom[0,0])*c0*3600;my=(nom[1]-nom[1,0])*3600
    a=np.radians(rot);mx,my=sgnx*(mx*np.cos(a)-my*np.sin(a)),sgny*(mx*np.sin(a)+my*np.cos(a))
    S=np.arange(-800,800,.4);C=np.arange(-24,24.1,.4);out=[]
    G,Cc=np.meshgrid(S,C)
    num=np.zeros(G.shape);den=np.zeros(G.shape);cnt=np.zeros(G.shape,int);per=np.zeros((K,)+G.shape,'f4')
    for j in range(K):
        x=nom[0,0]*0+ (G+kx[j]*G+mx[j])/3600;y=(ky[j]*G+Cc+my[j])/3600
        ix=np.round((ra1-nom[0,0]-x/c0)*c0/PX).astype(int);iy=np.round((nom[1,0]+y-d0)/PX).astype(int)
        ok=(ix>=0)&(iy>=0)&(ix<nx)&(iy<ny);v=np.zeros(G.shape);g=np.zeros(G.shape,bool)
        v[ok]=SN[j][iy[ok],ix[ok]];g[ok]=W[j][iy[ok],ix[ok]]
        num+=v*wt[j]*g;den+=wt[j]**2*g;cnt+=g;per[j]=v*g
    st=np.where(cnt>=8,num/np.sqrt(np.maximum(den,1e-9)),0)
    res=[];t=st.copy()
    for _ in range(4):
        i=np.unravel_index(t.argmax(),t.shape);res.append((round(t[i],2),round(G[i],1),round(Cc[i],1),int(cnt[i]),i));t[(abs(G-G[i])<4)&(abs(Cc-Cc[i])<4)]=0
    return res,per,(cnt>=8).mean(),st
r,per,fr,st=scan();print(ext,'coverage of box',round(fr,2),'std',st[st!=0].std().round(2));
for q in r:
    p=per[(slice(None),)+q[4]];print(q[:4],'nightly',[round(float((p[night==n]*wt[night==n]).sum()/np.sqrt((wt[night==n]**2*(p[night==n]!=0)).sum()+1e-9)),1) for n in np.unique(night)],'each',np.round(p,1))
print('nulls:');mm=[]
for a in [(-1,1,0),(1,-1,0),(-1,-1,0)]+[(1,1,r_) for r_ in (15,45,90,135,-30,-60,-90)]:
    q=scan(*a)[0];mm.append(q[0][0]);print(a,[x[0] for x in q],end=' | ')
print('\nnull max',max(mm),'sorted',sorted(mm)[::-1][:8])
sg=[];pr=[]
for x in P[1:]:
    s=(x[0,0]-nom[0,0])*c0*3600;i=int(round((s+800)/.4));cr=(x[1,0]-nom[1,0])*3600;j=int(round((cr+24)/.4))
    pr.append(0<=i<st.shape[1] and 0<=j<st.shape[0] and st[j,i]!=0)
print('clone fraction on usable pixels (>=8 epochs)',np.mean(pr))
# injection: add point sources of g=23.55 along clone tracks -> SN boost = 5*10**(-.4*(23.55-depth))
z5=5*10**(-.4*(23.55-np.array([float(v) for v in __import__('re').findall(r'\d\d\.\d+',open(f'st{ext}.log').read().split('depth (g)')[1])])));print('expected single-epoch S/N at g=23.55',z5.round(1),'stack',(np.minimum(z5,5)*wt).sum()/np.sqrt((wt**2).sum()))
