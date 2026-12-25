import pandas as pd,numpy as np
from astropy.timeseries import LombScargle as LS
import matplotlib;matplotlib.use('Agg');import matplotlib.pyplot as plt
def prep(h,flux=True):
    h=h.sort_values('mjd');h=h[h.err<.25];s=pd.Series(h.mag.values,index=h.mjd.values)
    t=h.mjd.values;m=h.mag.values
    tr=np.array([np.median(m[abs(t-a)<60]) if (abs(t-a)<60).sum()>=6 else np.nan for a in t])
    F=10**(-.4*(m-19)); T=10**(-.4*(tr-19));r=(F-T);e=F*h.err.values/1.0857
    k=np.isfinite(r)&(abs(m-tr)<.8);return t[k],r[k],e[k],(m-tr)[k],h.err.values[k]
z=pd.read_csv('ztf_lead.csv');n=pd.read_csv('ztf_nb.csv');fr=np.arange(.02,2.3,4e-5)
def run(d,lab):
    P=[prep(h) for o,h in d.groupby('oid') if len(h)>30];t,r,e,m,me=map(np.concatenate,zip(*P))
    for nm,a,b in(('flux',r,e),('mag',m,me)):
        p=LS(t,a,b).power(fr);out=[];q=p.copy()
        for _ in range(5): i=q.argmax();out.append((round(fr[i],5),round(1/fr[i],4),round(float(p[i]),3)));q[abs(fr-fr[i])<.002]=0
        print(lab,nm,len(t),out,flush=True)
    return t,r,e,m,me
R=run(z[z.filt=='zr'],'lead zr');G=run(z[z.filt=='zg'],'lead zg')
# neighbour control
best=[]
for o,h in n[n.filt=='zr'].groupby('oid'):
    if len(h)<250 or not 18<h.mag.median()<20.3: continue
    if np.hypot((h.ra.iloc[0]-29.09755)*.5126,h.dec.iloc[0]-59.16028)*3600<2: continue
    a=prep(h);p=LS(a[0],a[1],a[2]).power(fr);best.append((p.max(),fr[p.argmax()],LS(a[0],a[1],a[2]).power(.1929)))
b=np.array(best);print('neighbours n',len(b),'max powers',np.sort(b[:,0])[::-1][:6],'freqs',b[np.argsort(-b[:,0])[:6],1],'pow at .1929 max',b[:,2].max())
fig,ax=plt.subplots(1,2,figsize=(10,4))
for x,c,l in((R,'r','zr'),(G,'g','zg')):
    ph=(x[0]*.1929)%1;ax[0 if l=='zr' else 1].plot(np.r_[ph,ph+1],np.r_[x[3],x[3]],c+'.',ms=3);B=np.floor(ph*12);print(l,'phase-binned mag resid',[round(float(np.median(x[3][B==k])),3) for k in range(12)])
ax[0].invert_yaxis();plt.savefig('per.png')

a=pd.read_csv('ztf_lead.csv')
from astropy.timeseries import LombScargle as LS
x=R
f=np.arange(.1920,.1938,2e-6)
for nt in(1,2,3,4):
    p=LS(x[0],x[1],x[2],nterms=nt).power(f);print('nterms',nt,'P %.4f pow %.3f'%(1/f[p.argmax()],p.max()))
rng=np.random.default_rng(1);mx=[]
for _ in range(100):
    q=rng.permutation(len(x[1]));mx.append(LS(x[0],x[1][q],x[2][q]).power(np.arange(.02,2.3,1e-4)).max())
print('shuffle max of 100',max(mx))
