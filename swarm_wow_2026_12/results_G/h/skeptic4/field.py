import numpy as np
from astropy.io import fits
from rvA import fit,c
def L(n):
    h=fits.open(f'spec/spCFrame-b2-000{n}.fits',memmap=True)
    return {k:h[i].data for i,k in((0,'f'),(1,'iv'),(3,'w'),(5,'p'),(6,'s'))}
A,B=L(42695),L(42746);print('w sample',A['w'][0][:2])
def W(d,i):
    w=d['w'][i];return 10**w if w[0]<10 else w
pa,pb=A['p'],B['p'];cid={str(x).strip():i for i,x in enumerate(pb['CATALOGID']) if str(x).strip() not in('','0','-999')}
i0=[i for i in range(500) if abs(pa['RACAT'][i]-56.14178)<3e-4 and abs(pa['DECCAT'][i]+45.50044)<3e-4];print('target rows',i0,pa['FIBERID'][i0],[cid.get(str(pa['CATALOGID'][i]).strip()) for i in i0],'HELIO',[fits.getheader(f'spec/spCFrame-b2-000{n}.fits').get('HELIO_RV') for n in(42695,42746)])
g=np.arange(np.log(3850),np.log(5200),50/c)
def nrm(d,i,arr='f'):
    w=W(d,i);y=np.interp(g,np.log(w),np.where(d['iv'][i]>0,d[arr][i],np.nan if 0 else d[arr][i]));k=np.ones(201)/201
    s=np.convolve(np.pad(y,100,'edge'),k,'valid');return np.clip(y/np.where(abs(s)>0,s,1)-1,-1,1)
def cc(x,y):
    x=x[60:-60];l=np.arange(-14,15);q=[np.corrcoef(x,y[60+k:len(y)-60+k])[0,1] for k in l];j=int(np.argmax(q))
    if j in(0,28):return np.nan,q[j]
    return (l[j]+.5*(q[j-1]-q[j+1])/(q[j-1]-2*q[j]+q[j+1]))*50,q[j]
R=[]
for i in range(500):
    j=cid.get(str(pa['CATALOGID'][i]).strip())
    if j is None:continue
    v,p=cc(nrm(A,i),nrm(B,j));vs,ps=cc(nrm(A,i,'s'),nrm(B,j,'s'))
    R.append((i,j,v,p,vs,ps,pa['GAIA_G_MAG'][i],pa['BP_MAG'][i]-pa['RP_MAG'][i],pa['FIRSTCARTON'][i]))
import pandas as pd
R=pd.DataFrame(R,columns='i j dv peak dsky pksky G bprp carton'.split());R.to_csv('field.csv')
print('common',len(R));q=R[(R.peak>.5)];print('stars peak>.5:',len(q),'median',q.dv.median(),'MAD*1.48',1.48*(q.dv-q.dv.median()).abs().median(),'n|dv|>100',(abs(q.dv-q.dv.median())>100).sum())
t=i0[0];print(R[(abs(R.i-t)<=12)].to_string());print('same fibre row both nights among commons:',(R.i==R.j).sum())
wd=R[R.carton.astype(str).str.contains('wd',case=False)|((R.bprp<0.1)&(R.G<20.2)&(R.G>5))];print(wd.to_string())
for _,r in wd.iterrows():
    S=[(0,W(d,k),d['f'][k].astype(float),d['iv'][k].astype(float)) for d,k in((A,int(r.i)),(B,int(r.j)))]
    try:v,e,x,n=fit(S,[1,2,3,4,5]);print(int(r.i),round(r.G,2),np.round(v),np.round(e),'diff',round(v[1]-v[0]),'+-',round(np.hypot(*e)),'chi2/n',round(x/n,2),flush=True)
    except Exception as z:print(int(r.i),'fail',repr(z)[:80])
