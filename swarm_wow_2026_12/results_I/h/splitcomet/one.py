# how unusual is the OC2 - DA54 match? full asteroid population incl. all condition codes, osculating at -360 yr sample
import numpy as np,pandas as pd
z=np.load('E_ast.npz');E=z['E'];S=pd.read_parquet('S_ast.parquet');c=np.load('E_com.npz');Ec=c['E'];Sc=pd.read_parquet('S_com.parquet')
i=np.where(Sc.pdes.eq('2024 OC2'))[0][0]
def vec(q,e,inc,om,w):
    return q,e,np.stack([np.sin(inc)*np.sin(om),-np.sin(inc)*np.cos(om),np.cos(inc)],-1),np.stack([np.cos(om)*np.cos(w)-np.sin(om)*np.sin(w)*np.cos(inc),np.sin(om)*np.cos(w)+np.cos(om)*np.sin(w)*np.cos(inc),np.sin(w)*np.sin(inc)],-1)
T=range(0,101,2)
def mind(dO,pop):
    b=np.full(len(pop),9.)
    for j in T:
        q1,e1,h1,P1=vec(*Ec[j,i].astype(float));x=E[j][pop].astype(float);q2,e2,h2,P2=vec(x[:,0],x[:,1],x[:,2],x[:,3]+dO,x[:,4])
        d=np.sqrt((q1-q2)**2+(e1-e2)**2+np.maximum(2-2*h2@h1,0)+((e1+e2)/2)**2*np.maximum(2-2*P2@P1,0));b=np.fmin(b,d)
    return b
al=np.arange(len(S));r=mind(0,al);o=np.argsort(r)[:8]
print([(S.full_name[k].strip(),round(r[k],4),S.condition_code[k]) for k in o])
rng=np.random.default_rng(0);R=300;n={t:0 for t in (.0117,.03,.05,.08,.12)}
near=np.where((np.abs(np.nanmedian(E[:,:,0],0)-.6)<.2)&(np.abs(np.nanmedian(E[:,:,1],0)-.77)<.15))[0];print('pop near q,e:',len(near))
for k in range(R):
    x=mind(rng.uniform(0,2*np.pi,len(near)),near)
    for t in n:n[t]+=(x<t).sum()
print('expected random matches per search',{t:v/R for t,v in n.items()},'real',{t:int((r<t).sum()) for t in n})
for y in range(0,101,10):
    j=y;k=np.where(S.pdes.eq('2015 DA54'))[0][0];print(int(z['ts'][j]),np.round([*Ec[j,i][:2],*np.degrees(Ec[j,i][2:])],3),np.round([*E[j,k][:2],*np.degrees(E[j,k][2:])],3))
