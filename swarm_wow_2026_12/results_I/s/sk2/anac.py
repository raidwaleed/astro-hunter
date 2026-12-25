import numpy as np
z=np.load('C.npz');T=z['T'];E=z['E'];n=int(z['n']);N=z['names'];q,e,i,O,w=[E[:,:,k] for k in range(5)]
def dsh(a,b):
    q1,e1,i1,O1,w1=[E[:,a,k] for k in range(5)];q2,e2,i2,O2,w2=[E[:,b,k] for k in range(5)]
    dO=(O2-O1+np.pi)%(2*np.pi)-np.pi;S=4*np.sin((i2-i1)/2)**2+np.sin(i1)*np.sin(i2)*4*np.sin(dO/2)**2
    I=2*np.arcsin(np.sqrt(np.clip(S/4,0,1)));P=w2-w1+2*np.arcsin(np.clip(np.cos((i2+i1)/2)*np.sin(dO/2)/np.cos(I/2),-1,1))
    return np.sqrt((e2-e1)**2+(q2-q1)**2+S+((e1+e2)/2*2*np.sin(P/2))**2)
A=np.arange(n+1);B=A+n+1;c169=2*(n+1);off=c169+1;M=E.shape[1]-off
D=np.stack([dsh(np.full(n+1,a),B) for a in A],1)   # T,A,B
print('span',T[-1],'controls',M);fl=D.reshape(len(T),-1);print('t, D min/med/max over clone pairs');[print(int(T[j]),fl[j].min().round(4),np.median(fl[j]).round(4),fl[j].max().round(4)) for j in range(0,len(T),5)]
print('nominal: D now %.4f min %.4f at %d'%(D[0,0,0],D[:,0,0].min(),T[D[:,0,0].argmin()]),'pair-min median %.4f range %.4f-%.4f'%(np.median(fl.min(0)),fl.min(0).min(),fl.min(0).max()),'max over time nominal %.4f'%D[:,0,0].max())
print('vs 169P: OC2',dsh([0],[c169])[::10,0].round(3),'DA54',dsh([n+1],[c169])[::10,0].round(3))
# controls: exclude complex members (D<0.2 to OC2 or 169P now)
idx=np.arange(off,E.shape[1]);fam=(dsh(np.zeros(M,int),idx)[0]<.2)|(dsh(np.full(M,c169),idx)[0]<.2);print('family-like excluded',[(str(x).strip(),float(y.round(3))) for x,y in zip(N[fam],dsh(np.zeros(M,int),idx)[0][fam])])
c=idx[~fam];ii,jj=np.triu_indices(len(c),1);X=np.concatenate([dsh(c[ii[k:k+4000]],c[jj[k:k+4000]]) for k in range(0,len(ii),4000)],1);d0=X[0];real=D[0,0,0]
print('pairs',X.shape[1])
for lim in(real*1.0,.05,.08,.12,.15):
    k=d0<=lim
    if k.sum(): m=X[:,k];print('D0<=%.3f n=%d: median over pairs of [max D] %.3f, [time-median] %.3f, [min D] %.4f | frac staying<.05 whole %.3f, <.10 %.3f, min<.012 %.3f'%(lim,k.sum(),np.median(m.max(0)),np.median(np.median(m,0)),np.median(m.min(0)),(m.max(0)<.05).mean(),(m.max(0)<.1).mean(),(m.min(0)<.012).mean()))
best=np.argsort(X.max(0))[:8]
print('best-staying unrelated pairs:');[print('  ',str(N[c[ii[k]]-off]).strip(),'|',str(N[c[jj[k]]-off]).strip(),'now %.3f min %.3f max %.3f'%(d0[k],X[:,k].min(),X[:,k].max())) for k in best]
print('all control pairs with min D<.012 any time:',(X.min(0)<.012).sum(),'of',X.shape[1])
