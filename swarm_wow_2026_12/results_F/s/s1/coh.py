import io,zipfile,numpy as np,pandas as pd
from astropy.timeseries import LombScargle as LS
b=open('ep_own.bin','rb').read()
if b[:2]==b'PK': z=zipfile.ZipFile(io.BytesIO(b));b=z.read(z.namelist()[0])
d=pd.read_csv(io.BytesIO(b)).dropna(subset=['g_mag']);S=[]
t=d.g_obs_time.values;t=t+55196.5 if t.max()<20000 else t   # DR3-style time zero 2455197.5 JD
print('gaia mjd',t.min(),t.max());m=d.g_mag.values;k=np.ones(len(t),bool)
for _ in range(5): c=np.polyfit(t[k]-57500,m[k],3);r=m-np.polyval(c,t-57500);k=abs(r)<4*1.48*np.median(abs(r[k]))
S.append(('G',t[k],r[k],np.full(k.sum(),.03)))
z=pd.read_csv('ztf_lead.csv');z=z[(z.err<.12)].sort_values('mjd')
for f in('zr','zg','zi'):
  for o,h in z[z.filt==f].groupby('oid'):
    a=h.mjd.values;q=h.mag.values
    if len(a)<30: continue
    tr=np.array([np.median(q[abs(a-x)<60]) for x in a]);v=q-tr;w=abs(v)<.5;S.append((f,a[w],v[w],np.hypot(h.err.values[w],.06)))
Z=[np.concatenate([s[i] for s in S if s[0]=='zr']) for i in(1,2,3)]
P=5.1833;t0=58800
def ph(t,r,e,P,n):
    w=2*np.pi*(t-t0)*n/P;A=np.c_[np.ones_like(t),np.cos(w),np.sin(w)]/e[:,None];C=np.linalg.inv(A.T@A);c=C@A.T@(r/e);a=np.hypot(*c[1:]);return a,np.arctan2(c[2],c[1])/2/np.pi,np.sqrt(C[1,1])/a/2/np.pi
G=S[0][1:]
for lab,(t,r,e),lo,hi in[('G14-17',G,0,57800),('G17-20',G,57800,60000)]+[('zr',Z,a,b) for a,b in((58100,58600),(58600,58950),(58950,59300),(59300,59700),(59700,60100),(60100,61500))]:
    w=(t>lo)&(t<hi)
    if w.sum()>15: print(lab,lo,hi,w.sum(),'fund amp %.3f phase %.3f+-%.3f'%ph(t[w],r[w],e[w],P,1),'| 2nd harm amp %.3f phase %.3f+-%.3f'%ph(t[w],r[w],e[w],P,2))
f=np.arange(.185,.2,2e-6)
for lab,x in(('G',G),('zr',Z)):
  for n in(1,2):
    p=LS(*x,nterms=n).power(f);rng=np.random.default_rng(0);bs=[]
    for _ in range(40): i=rng.integers(0,len(x[0]),len(x[0]));q=LS(x[0][i],x[1][i],x[2][i],nterms=n).power(np.arange(.1915,.1945,1e-5));bs.append(1/np.arange(.1915,.1945,1e-5)[q.argmax()])
    print(lab,n,'P %.4f +- %.4f'%(1/f[p.argmax()],np.std(bs)))
g=np.arange(.02,2.3,1e-4);rng=np.random.default_rng(2);print('Gaia shuffle max/200',max(LS(G[0],rng.permutation(G[1]),G[2]).power(g).max() for _ in range(200)),'real',LS(*G).power(np.arange(.19,.196,1e-5)).max())
