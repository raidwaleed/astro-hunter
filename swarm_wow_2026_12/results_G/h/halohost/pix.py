# difference image from TESScut for TIC 219422823
import requests,io,zipfile,numpy as np,sys
from astropy.io import fits
from astropy.wcs import WCS
ra,de,P,T0,D=80.044175,-50.614834,3.969435,2181.110,0.045
for s in (31,32,33,64,67,87,98):
    try:
        r=requests.get('https://mast.stsci.edu/tesscut/api/v0.1/astrocut',params=dict(ra=ra,dec=de,x=11,y=11,sector=s),timeout=90);r.raise_for_status()
        z=zipfile.ZipFile(io.BytesIO(r.content))
        for n in z.namelist()[:1]:
            h=fits.open(io.BytesIO(z.read(n)));d=h[1].data;q=d['QUALITY']==0;t=d['TIME'][q];f=d['FLUX'][q].astype(float)
            ok=np.isfinite(t)&np.isfinite(f).all((1,2));t,f=t[ok],f[ok];f-=np.median(np.sort(f.reshape(len(f),-1),1)[:,:25],1)[:,None,None]
            x=(t-T0+P/2)%P-P/2;c=np.round((t-T0)/P);L=[]
            for k in np.unique(c):
                i=(c==k)&(np.abs(x)<D/2);a=(c==k)&(x>-.13)&(x<-.045);b=(c==k)&(x<.13)&(x>.045)
                if i.sum()>=3 and a.sum()>=5 and b.sum()>=5: L.append(.5*(f[a].mean(0)+f[b].mean(0))-f[i].mean(0))
            L=np.array(L);m=L.mean(0);e=L.std(0)/len(L)**.5;w=WCS(h[2].header);X,Y=w.all_world2pix([[ra,de]],0)[0]
            sn=m/e;med=np.median(f,0);fl=lambda I:(np.sum(I[3:8,3:8]*np.mgrid[3:8,3:8][1])/I[3:8,3:8].sum(),np.sum(I[3:8,3:8]*np.mgrid[3:8,3:8][0])/I[3:8,3:8].sum())
            print(s,'ntr',len(L),'star xy %.2f %.2f'%(X,Y),'diff centroid %.2f %.2f'%fl(m),'image centroid %.2f %.2f'%fl(med),'peak yx',np.unravel_index(np.argmax(m[2:9,2:9]),(7,7)),'3x3 depth ppm',round(1e6*m[4:7,4:7].sum()/med[4:7,4:7].sum()),flush=True)
            np.save(f'diff_{s}.npy',np.stack([m,e,med]))
    except Exception as ex: print(s,'FAILED',repr(ex)[:150],flush=True)
