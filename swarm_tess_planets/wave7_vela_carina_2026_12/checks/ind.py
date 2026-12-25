import glob,numpy as np,measure as M,pandas as pd
from astropy.io import fits
q=pd.read_pickle('w7/pass_lists.pkl').set_index('tic').loc[190500036];P,T,D=q.p,q.t0,q.dur
def load(f,c):
    h=fits.open(f);d=h[1].data;t=np.array(d['TIME'],float);x=np.array(d[c],float);ok=np.isfinite(t*x)&(np.array(d['QUALITY'])==0);t,x=t[ok],x[ok]/np.median(x[ok])
    k=np.floor(t*144).astype(int);u,i=np.unique(k,return_inverse=True);n=np.bincount(i);return h[0].header['SECTOR'],np.bincount(i,t)/n,np.bincount(i,x)/n
def ev(t,x):  # each transit against its own surroundings, straight line fitted outside the dip
    R=[]
    for n in range(int((t[0]-T)/P),int((t[-1]-T)/P)+2):
        y=(t-T-n*P);w=abs(y)<.35;o=w&(abs(y)>D*.6);i=w&(abs(y)<D*.45)
        if i.sum()<6 or (o&(y<0)).sum()<10 or (o&(y>0)).sum()<10: continue
        c=np.polyfit(y[o],x[o],1);r=x-np.polyval(c,y);s=1.4826*np.median(abs(r[o]));R.append((n,T+n*P,-1e6*r[i].mean(),1e6*s/np.sqrt(i.sum())*1.3))
    return R
for tag,g in(('SPOC 2-min PDCSAP','w7/spoc/tess*'),('SPOC 2-min SAP','w7/spoc/tess*'),('TESS-SPOC FFI','w7/spoc/hlsp*')):
    c='SAP_FLUX' if ' SAP' in tag else 'PDCSAP_FLUX';A=[]
    for f in sorted(glob.glob(g)):
        s,t,x=load(f,c)
        for n,tm,d,e in ev(t,x):A.append((s,n,tm,d,e))
    A=np.array(A);w=1/A[:,4]**2;m=(A[:,3]*w).sum()/w.sum();print(tag,'mean %.0f +- %.0f ppm, chi2 %.1f for %d transits'%(m,w.sum()**-.5,(w*(A[:,3]-m)**2).sum(),len(A)))
    for a in A:print('   S%d  n=%d  t=%.2f  %5.0f +- %3.0f'%tuple(a))
