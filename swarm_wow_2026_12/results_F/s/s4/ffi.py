import requests,io,zipfile,numpy as np
from astropy.io import fits
P=58.2664768/1440
for s in (70,71,42,43,44):
    try:
        r=requests.get('https://mast.stsci.edu/tesscut/api/v0.1/astrocut',params=dict(ra=58.31558,dec=9.94261,x=9,y=9,units='px',sector=s),timeout=100); z=zipfile.ZipFile(io.BytesIO(r.content)); h=fits.open(io.BytesIO(z.read(z.namelist()[0]))); d=h[1].data
        t=d['TIME'].astype(float); F=d['FLUX'].astype(float); ok=(d['QUALITY']==0)&np.isfinite(t)&np.isfinite(F).all((1,2)); t,F=t[ok],F[ok]
        bg=np.median(F.reshape(len(F),-1)[:,np.argsort(np.median(F,0).ravel())[:25]],1); ex=np.median(np.diff(t))*1440
        def det(y):
            from scipy.ndimage import median_filter
            y=y-median_filter(y,int(180/ex)|1); s=1.4826*np.median(abs(y)); return y,abs(y)<4*s
        M=np.zeros((9,9))
        for a in range(9):
            for b in range(9):
                y,k=det(F[:,a,b]-bg); x=2*np.pi*t[k]/P; A=np.array([np.ones(k.sum()),np.cos(x),np.sin(x),np.cos(2*x),np.sin(2*x)]).T; c=np.linalg.lstsq(A,y[k],rcond=None)[0]; e=np.std(y[k])*np.sqrt(2/k.sum()); M[a,b]=np.hypot(c[1],c[2])/e
        y,k=det((F[:,3:6,3:6]-bg[:,None,None]).sum((1,2))); tt,y=t[k],y[k]; f=np.arange(10,72 if ex>9 else 200,.01); Z=np.array([abs((y*np.exp(2j*np.pi*g*tt)).sum()) for g in f])**2*2/len(y)/np.var(y)
        i=Z.argmax(); print(s,'cad %.1f min n %d top f %.3f (P %.3f min) pw %.1f; at 24.714 %.1f; at 49.428 %.1f; 99.9%% %.1f'%(ex,len(y),f[i],1440/f[i],Z[i],Z[abs(f-24.71404)<.03].max(),Z[abs(f-49.42808)<.03].max(),np.percentile(Z,99.9))); print(np.round(M[2:7,2:7],1),flush=True)
    except Exception as e: print(s,repr(e)[:150],flush=True)
