from vet2 import *
I=pd.read_csv('idxs.csv')
def dc(t,F): return np.concatenate([[np.cos(2*np.pi*x*t),np.sin(2*np.pi*x*t)] for x in F]).T
# 1 SAP flux check
for tic,P,F in ((277565268,1.096021,[9.7468+k/1.096021 for k in (-3,-2,0,1,2,3,5)]+[19.4936+k/1.096021 for k in (-2,-1,0,1,2,3)]),(428942240,1.053097,[9.4333+k/1.053097 for k in (-8,-7,-6,-5,-4,-3,-2,-1,0,1,2,3,4)])):
    for fn,s in list(zip(I[I.tic==tic].file,I[I.tic==tic].sector))[-2:]:
        b=fetch(fn);d=fits.open(BytesIO(b))[1].data
        for col in ('SAP_FLUX','PDCSAP_FLUX'):
            t=np.array(d['TIME'],float);y=np.array(d[col],float);g=np.isfinite(t*y)&((d['QUALITY']&0b1000010111111)==0);t,y=t[g],y[g];y=y/np.median(y)-1
            M=harm(t,P,y,25);r=y-M@LS(M,y)[0]
            j=np.round((t-t[0])/DT).astype(int);z=np.zeros(j[-1]+1);w=z*0;z[j]=r;w[j]=1
            from scipy.ndimage import gaussian_filter1d as G
            r=r-(G(z,350)/np.maximum(G(w,350),1e-3))[j];k=abs(r)<6*1.4826*np.median(abs(r));t,r=t[k],r[k]
            c=LS(dc(t-t.mean(),F),r)[0];n=len(F);print(tic,s,col,'amp mmag',[(round(f,2),round(a*1e3,2)) for f,a in zip(F,np.hypot(c[0:2*n:2],c[1:2*n:2]))],'rms',round(r.std()*1e3,2))
# 2 HD 149420 null: peak-list pairs with wrong forb, both modes
P=3.394316
for fn,s in zip(I[I.tic==8669966].file,I[I.tic==8669966].sector):
    t,y,h=load(fetch(fn));t,r,_=clean(t,y,P);pk,T,sg=peaks(t,r,P,nmax=12)
    S=vscore(pk,[1/P],T,tol=.2)[0];g=np.random.default_rng(s);w=g.uniform(.5,3,3000)/P;w=w[(abs(w*P-1)>.12)&(abs(w*P-2)>.12)&(abs(w*P-.5)>.05)]
    z=vscore(pk,w,T,tol=.2);print('HD149420 S%d score %.1f, wrong>=true %d/%d, max wrong %.1f'%(s,S,np.sum(z>=S),len(z),z.max()),'peaks',[(round(u[0],3),round(u[1]*1e3,3)) for u in pk])
