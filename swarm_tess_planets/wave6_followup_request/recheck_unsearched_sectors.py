import numpy as np,requests,re,io,sys,zipfile
from astropy.io import fits
from astropy.wcs import WCS
def meas(t,f,P,T0,D,lab):
    # own detrend: running median 0.5d (8+ durations) with in-transit masked, then box depth vs random phases
    ph=(t-T0+P/2)%P-P/2; it=abs(ph)<D*.65; r=np.full(len(f),np.nan)
    for i in range(len(t)):
        a,b=np.searchsorted(t,[t[i]-.3,t[i]+.3]); k=np.arange(a,b); k=k[~it[k]]
        if len(k)>=8: 
            c=np.polyfit(t[k]-t[i],f[k],1) if len(k)<400 else np.polyfit(t[k][::5]-t[i],f[k][::5],1); r[i]=f[i]/np.polyval(c,0)-1
    q=np.isfinite(r);T,r=t[q],r[q];s=1.4826*np.median(abs(r-np.median(r)));k=abs(r)<5*s;T,r=T[k],r[k]
    def d(t0):
        h=abs((T-t0+P/2)%P-P/2);a=h<D*.42;b=(h>D*.75)&(h<D*3)
        return (np.median(r[b])-r[a].mean())*1e6 if a.sum()>2 and b.sum()>5 else np.nan
    z=np.array([d(T0+x) for x in np.linspace(D*1.3,P-D*1.3,300)]);z=z[np.isfinite(z)]
    x=d(T0);e=1.4826*np.median(abs(z-np.median(z)));print(lab,f'n={len(T)} depth {x:.0f} +- {e:.0f} ppm ({x/e:.1f} sigma), random phases as deep: {(z>=x).mean():.3f}',flush=True)
w=sys.argv[1]
if w=='410':
    base='https://archive.stsci.edu/missions/tess/tid/'
    t='410308061'.zfill(16); s='s0013'
    u=f"{base}{s}/{t[:4]}/{t[4:8]}/{t[8:12]}/{t[12:]}/"
    h=requests.get(u,timeout=60).text; m=re.findall(r'href="([^"]*_lc\.fits)"',h); print(u,m)
    x=fits.open(io.BytesIO(requests.get(u+m[0].split('/')[-1],timeout=100).content))[1].data
    for c in('SAP_FLUX','PDCSAP_FLUX'):
        ok=(x['QUALITY']==0)&np.isfinite(x[c])&np.isfinite(x['TIME']);T=x['TIME'][ok].astype(float);F=x[c][ok].astype(float)
        n=len(T)//5*5;T=T[:n].reshape(-1,5).mean(1);F=F[:n].reshape(-1,5).mean(1)
        meas(T,F/np.median(F),.892126,.0533,.96/24,'410308061 S13 2min '+c)
else:
    s=int(w);ra,de=224.434704804,-40.7054075555
    b=requests.get(f'https://mast.stsci.edu/tesscut/api/v0.1/astrocut?ra={ra}&dec={de}&y=13&x=13&sector={s}',timeout=110).content
    z=zipfile.ZipFile(io.BytesIO(b))
    for n in z.namelist():
        H=fits.open(io.BytesIO(z.read(n)));d=H[1].data;ok=(d['QUALITY']==0);T=d['TIME'][ok].astype(float);C=d['FLUX'][ok].astype(float)
        x,y=WCS(H[2].header).all_world2pix([[ra,de]],0)[0];Y,X=np.mgrid[:13,:13];R=np.hypot(X-x,Y-y);M=np.median(C,0)
        sky=(R>3)&(M<np.percentile(M,30));bg=np.median(C[:,sky],1);good=bg<np.percentile(bg,85)
        F=(C[:,R<1.3]-bg[:,None]).sum(1);F=F/np.median(F)
        # remove pointing/scatter terms from distant bright pixels, fitted out of transit
        P,T0,D=3.23319,3971.946,1.4/24; it=abs((T-T0+P/2)%P-P/2)<D*.65
        O=C[:,(R>4)]-bg[:,None];O=O/np.median(abs(O),0).clip(5);O-=np.median(O,0);U=np.linalg.svd(O[good]-O[good].mean(0),full_matrices=False)[2][:3]
        A=np.c_[np.ones(len(T)),(O@U.T),bg-np.median(bg)];q=good&~it;co=np.linalg.lstsq(A[q],F[q],rcond=None)[0];F=F-A@co+1
        meas(T[good],F[good],P,T0,D,f'276217653 S{s} own FFI photometry')
