import requests,io,zipfile,numpy as np
from astropy.io import fits
from astropy.timeseries import LombScargle
for s in (55,81,82):
    r=requests.get(f'https://mast.stsci.edu/tesscut/api/v0.1/astrocut?ra=313.25438&dec=4.17638&x=11&y=11&units=px&sector={s}',timeout=100)
    z=zipfile.ZipFile(io.BytesIO(r.content));h=fits.open(io.BytesIO(z.read(z.namelist()[0])));d=h[1].data
    k=d['QUALITY']==0;t=d['TIME'][k];f=d['FLUX'][k].astype(float)
    ap=f[:,4:7,4:7].sum((1,2));bg=np.median(np.sort(f.reshape(len(f),-1),1)[:,:40],1)*9
    y=ap-bg;ok=np.isfinite(y)&np.isfinite(t)&(y>0);t,y=t[ok],y[ok];n=int(1.0/np.median(np.diff(t)))|1
    from scipy.ndimage import median_filter
    y=y/median_filter(y,n)-1;q=abs(y)<5*1.483*np.median(abs(y));t,y=t[q],y[q]
    fr=np.linspace(1.2,min(70,.5/np.median(np.diff(t))),60000);p=LombScargle(t,y).power(fr,normalization='psd');a=2*np.sqrt(p/len(t))*1e3
    o=np.argsort(p)[::-1];L=[]
    for i in o:
        if all(abs(fr[i]-x)>.15 for x,_ in L): L.append((fr[i],a[i]))
        if len(L)==6:break
    print(s,len(t),'rms ppt %.2f'%(y.std()*1e3),'med amp %.3f'%np.median(a),[(round(24/x,3),round(v,2)) for x,v in L],flush=True)
