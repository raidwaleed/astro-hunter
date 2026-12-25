import pandas as pd,numpy as np,sys
from scipy.spatial import cKDTree
mode,scale,part=sys.argv[1],sys.argv[2],sys.argv[3]   # real|perm|shift|all(control, labels ignored)
ra_,rv_,hw,o1,o2,step={'n':(1.5,.04,1.0,3,10,1.0),'m':(2.5,.05,2.0,5,15,1.0),'b':(4.,.07,5.,10,25,3.)}[scale]
d=pd.read_parquet('clean.parquet',columns=['jd','iau','sol','scl','bet','vg','yr','lat','lon'])
d=d.sort_values('jd'); j=d.jd.values
dup=np.zeros(len(d),bool)
for k in(1,2,3,4):
    a=(j[k:]-j[:-k])*86400<1.5
    near=np.hypot(d.lat.values[k:]-d.lat.values[:-k],(d.lon.values[k:]-d.lon.values[:-k])*.7)<1.5
    dup[k:]|=a&near
print('dups',dup.sum()); d=d[~dup]
vc=d.iau.value_counts(); d=d[(d.iau<0)|(d.iau.map(vc)<=200)]
rng=np.random.default_rng(int(sys.argv[4]) if len(sys.argv)>4 else 1)
sol=d.sol.values.astype(float).copy(); yr=d.yr.values
if mode=='perm':   # permute solar longitude inside 20-deg blocks of each year: destroys narrow clusters, keeps slow structure
    off=rng.uniform(0,20); blk=((sol+off)//20).astype(int)+yr*100
    o=np.lexsort((rng.random(len(sol)),blk)); o2_=np.lexsort((np.arange(len(sol)),blk)); s2=sol.copy(); s2[o2_]=sol[o]; sol=s2
if mode=='shift':  # shift each year by its own solar longitude: kills annual repetition
    for y in range(2018,2027): sol[yr==y]=(sol[yr==y]+20*(y-2018)+rng.uniform(0,10))%360
l,b=np.radians(d.scl.values.astype(float)),np.radians(d.bet.values.astype(float))
U=np.c_[np.cos(b)*np.cos(l),np.cos(b)*np.sin(l),np.sin(b)]; lv=np.log(d.vg.values.astype(float))
f=np.c_[U/np.radians(ra_),lv/rv_]; g=np.c_[U/np.radians(12),lv/.25]
vis=d.lat.values>0
R=[]
lo,hi=(0,360) if part=='x' else ((0,180) if part=='0' else (180,360))
import time;T0=time.time()
for s in np.arange(lo,hi,step):
    if s%30==0: print(s,round(time.time()-T0),len(R),flush=True)
    ds=(sol-s+180)%360-180
    on=np.abs(ds)<=hw; A=(ds<-o1)&(ds>=-o2); B=(ds>o1)&(ds<=o2)
    c=np.where(on&(np.abs(ds)<=step/2))[0] if hw>step else np.where(on)[0]
    if len(c)<5: continue
    tn=cKDTree(f[on]); n=tn.query_ball_point(f[c],1.,return_length=True)
    k=n>=6; c,n=c[k],n[k]
    if not len(c):continue
    ta,tb=cKDTree(f[A]),cKDTree(f[B])
    na=ta.query_ball_point(f[c],1.,return_length=True); nb=tb.query_ball_point(f[c],1.,return_length=True)
    q=on.sum()/(A.sum()+B.sum()); e=(na+nb+1)*q
    k=(n-e)/np.sqrt(e+1)>2.5; c,n,na,nb=c[k],n[k],na[k],nb[k]
    # local maximum thinning
    o=np.argsort(-(n-e[k])/np.sqrt(e[k]+1)); used=np.zeros(len(c),bool); keep=[]
    if len(c)==0: continue
    tc=cKDTree(f[c])
    for i in o:
        if used[i]:continue
        keep.append(i); used[tc.query_ball_point(f[c[i]],1.5)]=True
    c,n,na,nb=c[keep],n[keep],na[keep],nb[keep]
    rn,rA,rB=[cKDTree(g[m]).query_ball_point(g[c],1.,return_length=True) for m in(on,A,B)]
    rn=rn-n; rA=rA-na; rB=rB-nb
    tA=np.maximum(rn,1)/np.maximum(rA,1);tB=np.maximum(rn,1)/np.maximum(rB,1)
    eA,eB=(na+.5)*tA,(nb+.5)*tB; e=np.maximum((eA+eB)/2,.3); t=(tA+tB)/2/2
    # Li-Ma with off counts na+nb
    noff=na+nb+.5; tau=e/noff
    S=np.sqrt(2*np.maximum(n*np.log((1+tau)/tau*n/(n+noff))+noff*np.log((1+tau)*noff/(n+noff)),0))*np.sign(n-e)
    for i in range(len(c)):
        if S[i]<4: continue
        m=np.where(on)[0][tn.query_ball_point(f[c[i]],1.)]
        moff=np.r_[np.where(A)[0][ta.query_ball_point(f[c[i]],1.)],np.where(B)[0][tb.query_ball_point(f[c[i]],1.)]]
        yn=np.bincount(yr[m]-2018,minlength=9); yo=np.bincount(yr[moff]-2018,minlength=9)
        won=np.bincount(yr[on]-2018,minlength=9); wof=np.bincount(yr[A|B]-2018,minlength=9)
        ye=np.maximum(e[i]*won/won.sum(),.05)   # expected per year by year exposure
        L0=np.degrees(np.arctan2(U[m,1].mean(),U[m,0].mean()))%360
        R.append((s,L0,np.degrees(np.median(b[m])),np.median(d.vg.values[m]),n[i],e[i],S[i],eA[i],eB[i],*yn,*np.round(ye,2)))
D=pd.DataFrame(R,columns='sol scl bet vg n e S eA eB'.split()+[f'n{y}' for y in range(18,27)]+[f'e{y}' for y in range(18,27)])
D.to_csv(f'out_{mode}_{scale}_{part}{sys.argv[4] if len(sys.argv)>4 else ""}.csv',index=False); print(len(D),(D.S>5).sum(),(D.S>6).sum(),(D.S>7).sum())
