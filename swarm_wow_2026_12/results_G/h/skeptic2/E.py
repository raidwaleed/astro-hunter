import pandas as pd,numpy as np
l=pd.read_csv('lam_E_1.csv').replace(-9999,np.nan); l=l[l.coadd==0]; V=[]
for n,q in l.groupby('mjd'):
    b,r=q.rv_b1.dropna(),q.rv_r1.dropna()
    if len(b) and len(r): V.append(((q.lmjm/1440).mean(),(b.median()+r.median())/2,b.median(),r.median(),len(q),q.snr.median()))
V=np.array(V); print(len(V)); print(V.round(2)); 
s=np.maximum(1.5,abs(V[:,2]-V[:,3])/2); t,v=V[:,0],V[:,1]
P=1/np.linspace(1/500,1/1.2,60000)
def c(p,nh=1,v=v): z=2*np.pi*t/p; M=np.c_[np.ones(len(t)),*[f(k*z) for k in range(1,nh+1) for f in(np.cos,np.sin)]]/s[:,None]; q=np.linalg.lstsq(M,v/s,rcond=None)[0]; r=v/s-M@q; return r@r,q
ch=np.array([c(p)[0] for p in P]); o=np.argsort(ch); pk=[]
for i in o:
    if all(abs(P[i]/P[j]-1)>.01 for j in pk): pk.append(i)
    if len(pk)==8: break
print('const',c(1e9)[0]); print([(round(P[i],3),round(ch[i],1),round(np.hypot(*c(P[i])[1][1:3]),1)) for i in pk])
a=pd.read_csv('lam_E_1.csv').replace(-9999,np.nan); print(a[['teff_lasp','logg_lasp','feh_lasp','vsini_lasp','teff_cnn','logg_cnn']].describe().loc[['count','mean','std','min','max']])
