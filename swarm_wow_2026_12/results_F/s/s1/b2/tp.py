import numpy as np
from astropy.timeseries import LombScargle as LS
import requests,io,zipfile
from astropy.io import fits
def red(t,I):
    I=np.asarray(I,float);n=I.shape[1];c=n//2;yy,xx=np.mgrid[:n,:n];r=np.hypot(xx-c,yy-c)
    b=np.floor(t*24);u=np.unique(b);J=np.array([np.nanmedian(I[b==k],0) for k in u]);T=(u+.5)/24
    f=J[:,r<2.3].sum(1)-np.nanpercentile(J[:,(r>5)&(r<9)],35,axis=1)*(r<2.3).sum();f/=np.nanmedian(f);return T,f
def ana(T,f,lab):
    k=np.isfinite(f);T,f=T[k],f[k]
    tr=np.array([np.median(f[abs(T-a)<1.]) for a in T]);x=(f/tr-1)*1e3;k=abs(x)<5*1.48*np.median(abs(x))
    fr=np.arange(.3,11,.01);p=LS(T[k],x[k]).power(fr,normalization='psd');A=LS(T[k],x[k]);out=[];y=x[k].copy()
    for _ in range(5):
        p=LS(T[k],y).power(fr);i=p.argmax();m=LS(T[k],y).model_parameters(fr[i]);out.append((round(fr[i],2),round(float(np.hypot(m[1],m[2])),2)));y=y-LS(T[k],y).model(T[k],fr[i])
    print(lab,'n',k.sum(),'rms(1.48MAD) %.2f'%(1.48*np.median(abs(x[k]))),'peaks (c/d, mmag)',out,flush=True)
for s in(5,6,7,32,33):
    r=requests.get(f'https://mast.stsci.edu/tesscut/api/v0.1/astrocut?ra=89.854274&dec=-43.511947&x=25&y=25&units=px&sector={s}',timeout=200);z=zipfile.ZipFile(io.BytesIO(r.content));d=fits.open(io.BytesIO(z.read(z.namelist()[0])))[1].data
    ok=((d['QUALITY']&0b1000000010111111)==0)&np.isfinite(d['TIME']);ana(*red(d['TIME'][ok],d['FLUX'][ok]),f'S{s}')
