# which Gaia star dims? fit difference image with a fixed-shape PSF at each star position (TESScut)
import requests,io,zipfile,numpy as np
from astropy.io import fits
from astropy.wcs import WCS
from scipy.optimize import least_squares
from scipy.special import erf
P,T0,D=3.969435,2181.110,0.045
S=dict(A=(80.044208,-50.614882),wide=(80.039802,-50.617048),bg16p9=(80.046179,-50.615080))
Y,X=np.mgrid[:11,:11]
def psf(x,y,s):
    g=lambda u,c:.5*(erf((u-c+.5)/s/2**.5)-erf((u-c-.5)/s/2**.5));return g(X,x)*g(Y,y)
tot={k:0 for k in S};off=[]
for s in (5,6,31,32,33,67,87,98):
    try:
        r=requests.get('https://mast.stsci.edu/tesscut/api/v0.1/astrocut',params=dict(ra=S['A'][0],dec=S['A'][1],x=11,y=11,sector=s),timeout=90);r.raise_for_status()
        z=zipfile.ZipFile(io.BytesIO(r.content));h=fits.open(io.BytesIO(z.read(z.namelist()[0])))
        d=h[1].data;q=d['QUALITY']==0;t=d['TIME'][q];f=d['FLUX'][q].astype(float);ok=np.isfinite(t)&np.isfinite(f).all((1,2));t,f=t[ok],f[ok]
        f-=np.median(np.sort(f.reshape(len(f),-1),1)[:,:25],1)[:,None,None]
        x=(t-T0+P/2)%P-P/2;c=np.round((t-T0)/P);L=[]
        for k in np.unique(c):
            i=(c==k)&(abs(x)<D/2);a=(c==k)&(x>-.13)&(x<-.045);b=(c==k)&(x<.13)&(x>.045)
            if i.sum()>=2 and a.sum()>=3 and b.sum()>=3: L.append(.5*(f[a].mean(0)+f[b].mean(0))-f[i].mean(0))
        L=np.array(L);m=np.mean(L,0);e=np.maximum(L.std(0,ddof=1)/len(L)**.5,np.median(L.std(0,ddof=1))/len(L)**.5)
        w=WCS(h[2].header);med=np.median(f,0)
        x0,y0=w.all_world2pix([S['A']],0)[0]
        W=(abs(X-x0)<3)&(abs(Y-y0)<3)
        # PSF width and WCS shift from the direct image: star A plus the G=12.3 neighbour 47" away
        nb=w.all_world2pix([(80.026014,-50.608571)],0)[0]
        g=lambda p:((p[0]*psf(x0+p[1],y0+p[2],p[3])+p[4]*psf(nb[0]+p[1],nb[1]+p[2],p[3])+p[5]-med)[W]).ravel()
        o=least_squares(g,[med[W].sum(),0,0,.7,med[W].sum()*.5,0]).x
        out={}
        for k,v in S.items():
            a,b=w.all_world2pix([v],0)[0]
            M=np.c_[psf(a+o[1],b+o[2],o[3])[W]/e[W],1/e[W]];y=m[W]/e[W];cf,*_=np.linalg.lstsq(M,y,rcond=None);out[k]=((y-M@cf)**2).sum();tot[k]+=out[k]
        q=least_squares(lambda p:((p[0]*psf(p[1],p[2],o[3])+p[3]-m)/e)[W],[m[W].max()*3,x0,y0,0])
        cov=np.linalg.pinv(q.jac.T@q.jac)*max(1,2*q.cost/(W.sum()-4))
        ra,de=w.all_pix2world([[q.x[1]-o[1],q.x[2]-o[2]]],0)[0]
        dx=(ra-S['A'][0])*3600*np.cos(np.radians(de));dy=(de-S['A'][1])*3600;er=21*np.sqrt((cov[1,1]+cov[2,2])/2)
        off.append((dx,dy,er));print(s,len(L),'wcs shift %.2f %.2f sig %.2f'%tuple(o[1:4]),{k:round(v,1) for k,v in out.items()},'offset E %.1f N %.1f +-%.1f arcsec'%(dx,dy,er),flush=True)
    except Exception as x: print(s,'FAILED',repr(x)[:150],flush=True)
o=np.array(off);wt=1/o[:,2]**2;print('sum chi2',tot,'mean offset E %.1f N %.1f +- %.1f'%((o[:,0]*wt).sum()/wt.sum(),(o[:,1]*wt).sum()/wt.sum(),wt.sum()**-.5),'median',np.median(o[:,:2],0),'expected: A 0,0; close comp -0.8,0.3; wide -10.1,-7.8; bg 4.5,-0.7')
