from vet import *
i=pd.read_csv('idxs.csv');f=i[i.tic==66744681].file.iloc[0];b=fetch(f)
from astropy.io import fits
from io import BytesIO
for col in ('PDCSAP','SAP'):
  for P in (1.570103,):
    t,y,h=load(b)
    if col=='SAP':
        d=fits.open(BytesIO(b))[1].data;g=np.isfinite(d['TIME'])&np.isfinite(d['SAP_FLUX'])&(d['QUALITY']&0b1000010111111==0);t=np.array(d['TIME'][g],float);y=np.array(d['SAP_FLUX'][g],float);y=y/np.median(y)-1
    M=harm(t,P,y,12);
    from scipy.ndimage import median_filter
    r=y-M@LS(M,y)[0]; 
    j=np.round((t-t[0])/DT).astype(int);n=j[-1]+1;z=np.zeros(n);w=np.zeros(n);z[j]=r;w[j]=1
    from scipy.ndimage import gaussian_filter1d as G
    r=r-(G(z,120)/np.maximum(G(w,120),1e-3))[j];k=abs(r)<5*1.4826*np.median(abs(r));t2,r=t[k],r[k]
    fq,A=aspec(t2,r,8);T=t2[-1]-t2[0]
    print(col,len(t2),'T',T,'rms',r.std())
    # greedy peaks 2-20
    pk,T,s=peaks(t2,r,P,nmax=16,fmin=2,fmax=20,snr=4)
    for u in pk: print('  %.4f A=%.1f ppm snr %.1f  f/forb=%.3f'%(u[0],u[1]*1e6,u[2],u[0]*P),'err',round(errf(T,len(t2)/5,s*2,u[1])*P,4))
    F=np.array([ (11.808+k)/P for k in range(-4,10)]);
    # amplitude at comb teeth, phase of comb fitted
    best=[]
    for o in np.arange(0,1,.01):
        Q=(11+o+np.arange(-3,8))/P;M=np.concatenate([[np.cos(2*np.pi*q*t2),np.sin(2*np.pi*q*t2)] for q in Q]).T;c=LS(M,r)[0];best.append(np.sum(c**2))
    best=np.array(best);print('comb power by offset: max at',best.argmax()/100,best.max()/np.median(best),np.round(best[::5]/np.median(best),2).tolist())
