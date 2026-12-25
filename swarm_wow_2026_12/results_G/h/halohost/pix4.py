import io,zipfile,requests,numpy as np
from astropy.io import fits
from astropy.wcs import WCS
from scipy.optimize import least_squares
from concurrent.futures import ThreadPoolExecutor
ra0,de0=225.867508,68.551470
Y,X=np.mgrid[:13,:13]
nb={'target':(225.867508,68.551470)}
def get(s):
    for k in range(3):
        try:
            r=requests.get('https://mast.stsci.edu/tesscut/api/v0.1/astrocut',params=dict(ra=ra0,dec=de0,x=13,y=13,sector=s),timeout=60);r.raise_for_status();return r.content
        except Exception as e: x=e
    return None
E=[(15,1722.70,.05,.13),(41,2431.78,.07,.30),(47,2605.63,.03,.12),(76,3380.49,.03,.13)]
with ThreadPoolExecutor(4) as ex: C=list(ex.map(lambda e:get(e[0]),E))
def gfit(m,e,x0,y0):
    q=least_squares(lambda p:((p[0]*np.exp(-((X-p[1])**2+(Y-p[2])**2)/2/p[4]**2)+p[3]-m)/e)[(abs(X-x0)<3.5)&(abs(Y-y0)<3.5)],[m[5:8,5:8].max(),x0,y0,0,.8],bounds=([0,x0-3,y0-3,-np.inf,.5],[np.inf,x0+3,y0+3,np.inf,1.3]))
    return q,np.linalg.pinv(q.jac.T@q.jac)
for (s,t0,hw,out),b in zip(E,C):
    if b is None: print(s,'FAILED');continue
    z=zipfile.ZipFile(io.BytesIO(b))
    for nme in z.namelist():
        h=fits.open(io.BytesIO(z.read(nme)));d=h[1].data;t=d['TIME'];f=d['FLUX'].astype(float);ok=np.isfinite(t)&np.isfinite(f).all((1,2))&(f.reshape(len(f),-1).sum(1)>0);t,f=t[ok],f[ok]
        f=f-np.median(np.sort(f.reshape(len(f),-1),1)[:,:35],1)[:,None,None]
        i=abs(t-t0)<hw;a=(t<t0-out)&(t>t0-out-.2);c=(t>t0+out)&(t<t0+out+.2)
        if i.sum()<3 or a.sum()<3 or c.sum()<3: print(s,nme[:20],'no cadences',i.sum(),a.sum(),c.sum());continue
        m=.5*(f[a].mean(0)+f[c].mean(0))-f[i].mean(0);e=np.sqrt(f[a].var(0)/a.sum()/4+f[c].var(0)/c.sum()/4+f[i].var(0)/i.sum())
        w=WCS(h[2].header);x0,y0=w.all_world2pix([[ra0,de0]],0)[0]
        im=np.median(f[a|c],0);q,cv=gfit(m,e,x0,y0);q2,_=gfit(im,np.full_like(im,im.max()*.01),x0,y0)
        r1=w.all_pix2world([q.x[1:3]],0)[0];r2=w.all_pix2world([q2.x[1:3]],0)[0]
        of=lambda A,B:((A[0]-B[0])*3600*np.cos(np.radians(de0)),(A[1]-B[1])*3600)
        chi=2*q.cost/45;print('S%d n %d dip-minus-catalogue E %.1f N %.1f; dip-minus-direct-image E %.1f N %.1f; +-%.1f arcsec (chi2r %.1f); 3x3 depth %.0f ppm; 5x5 %.0f'%(s,i.sum(),*of(r1,(ra0,de0)),*of(r1,r2),21*np.sqrt((cv[1,1]+cv[2,2])/2*max(1,chi)),chi,1e6*m[5:8,5:8].sum()/im[5:8,5:8].sum(),1e6*m[4:9,4:9].sum()/im[4:9,4:9].sum()),flush=True)
