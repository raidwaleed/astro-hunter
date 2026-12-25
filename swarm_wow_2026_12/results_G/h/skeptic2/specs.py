import numpy as np
from astropy.io import fits
c=299792.458
# C: SDSS sub-exposures
h=fits.open('sdC.fits'); print([(x.name) for x in h][:20]); 
L=[4861.35,4340.47,4101.74,3970.08,3889.06,6562.8]
def rvfit(w,f,iv,lines=L,hw=45):
    # gaussian+lorentz-like template: joint v with free depth/width per line
    v=np.arange(-600,601,5.); chi=np.zeros(len(v)); n=0
    for l in lines:
        m=(abs(w-l)<hw)&(iv>0)
        if m.sum()<15: continue
        n+=1
        X=w[m]; Y=f[m]; W=np.sqrt(iv[m]); u=(X-l)/hw
        for k,vv in enumerate(v):
            lc=l*(1+vv/c); b=1e99
            for g in (4,8,14):
                M=np.c_[np.ones(m.sum()),u,1/(1+((X-lc)/g)**2),np.exp(-.5*((X-lc)/3)**2)]*W[:,None]; q=np.linalg.lstsq(M,Y*W,rcond=None); r=Y*W-M@q[0]; b=min(b,r@r)
            chi[k]+=b
    if n==0: return None
    i=chi.argmin(); s=max(1,1); dc=chi-chi[i]; red=chi[i]/ (n*30); ok=v[dc<max(1,red)]; return v[i],(ok.max()-ok.min())/2+2.5,n,round(red,2)
d=h[1].data; w=10**d['loglam']; vac=lambda l:l*1.000277
print('SDSS coadd (helio, vac)',rvfit(w/1.000277,d['flux'],d['ivar'],L[:5]))
for x in h[4:]:
    q=x.data; print(x.name,x.header.get('TAI-BEG'),x.header.get('EXPTIME'),rvfit(10**q['loglam']/1.000277,q['flux'],q['ivar'],L[:5]))
# B: LAMOST MRS
h=fits.open('mrsB.fits.gz')
for x in h[1:]:
    q=x.data; w=q['WAVELENGTH'][0].astype(float)/1.000276; f=q['FLUX'][0].astype(float); iv=q['IVAR'][0].astype(float); n=q['NORMALIZATION'][0]
    k=iv>0
    if 'R' in x.name[:2] or x.name.endswith('R'):
        def ew(l,hw,a,b):
            m=(abs(w-l)<hw)&k; o=(abs(w-l)>a)&(abs(w-l)<b)&k; p=np.polyfit(w[o]-l,f[o],1); r=f/np.polyval(p,w-l); dw=np.gradient(w); return round(np.sum((1-r[m])*dw[m]),2),round(np.std(r[o])*np.sqrt(m.sum())*dw[m].mean(),2),round(r[m][abs(w[m]-l)<3].mean(),2)
        print(x.name,x.header.get('LMJM'),'Ha EW,err,core',ew(6562.8,18,25,60),'HeI6678',ew(6678.15,6,9,25),'Ca6439',ew(6439.1,2,3,10),'Fe6495',ew(6495,2,3,10),'RV Ha',rvfit(w,f,iv,[6562.8],40))
    else: 
        m=lambda a,b:(w>a)&(w<b)&k
        print(x.name,'Mgb',round(1-f[m(5164,5186)].mean()/f[m(5120,5155)|m(5200,5225)].mean(),3),'HeI5015',round(1-f[m(5013,5018)].mean()/f[m(5000,5010)|m(5022,5035)].mean(),3))
