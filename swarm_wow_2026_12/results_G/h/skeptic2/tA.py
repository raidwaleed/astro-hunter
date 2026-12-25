import requests,re,numpy as np,os
from astropy.io import fits
U=[]
for s in(18,42,43,44,58,70,71,85): U.append(f'mast:HLSP/qlp/s{s:04d}/0000/0004/0541/6870/hlsp_qlp_tess_ffi_s{s:04d}-0000000405416870_tess_v01_llc.fits')
T=[];Y=[];S=[]
for u in U:
    p='lc/'+u.split('/')[-1]
    if not os.path.exists(p):
        r=requests.get('https://mast.stsci.edu/api/v0.1/Download/file',params={'uri':u},timeout=60); open(p,'wb').write(r.content)
    d=fits.open(p)[1].data; n=d.names; q=d['QUALITY']==0; t=d['TIME'][q]; f=d['SAP_FLUX'][q].astype(float); k=np.isfinite(t+f); t,f=t[k],f[k]; f/=np.median(f)
    n=int(round(1/24/np.median(np.diff(t))))
    from scipy.ndimage import median_filter
    b=median_filter(f,size=int(round(.9/np.median(np.diff(t))))|1,mode='nearest'); y=f/b; sd=1.48*np.median(abs(y-1)); s=int(re.search(r's(\d{4})',u)[1])
    e=(t-t[0]>.7)&(t[-1]-t>.7); 
    dt=np.r_[1,np.diff(t)]; near=np.zeros(len(t),bool)
    for i in np.where(dt>.3)[0]: near|=(abs(t-t[i])<.7)|(abs(t-t[i-1])<.7)
    y,t2=y[e&~near],t[e&~near]
    n2=max(1,int(round(2/24/np.median(np.diff(t2))))); bb=np.convolve(y-1,np.ones(n2)/n2,'same')
    print(s,len(t),'raw range %.4f'%np.ptp(np.percentile(f,[2,98])),'point sd ppm',round(sd*1e6),'2h-bin min/max ppm',round(bb.min()*1e6),round(bb.max()*1e6)); T.append(t2);Y.append(y);S.append(np.full(len(y),s))
t=np.concatenate(T);y=np.concatenate(Y)-1; k=abs(y)<6*1.48*np.median(abs(y)); 
# sinusoid/BLS search for periodic signal 0.2-12 d
fr=np.arange(1/12,1/.2,.1/ (t.max()-t.min())*3); 
print('n',len(t),'nfreq',len(fr)); 
from astropy.timeseries import BoxLeastSquares as B
nb=int(round(30/1440/np.median(np.diff(t)))) ; 
g=np.round(t/(30/1440)); u=np.unique(g,return_inverse=True)[1]; tb=np.bincount(u,t)/np.bincount(u); yb=np.bincount(u,y)/np.bincount(u)
sd=1.48*np.median(abs(yb)); m=yb<4*sd; tb,yb=tb[m],yb[m]
for lab,z in(('real',yb),('flipped',-yb)):
    r=B(tb,z,dy=np.full(len(z),sd)).power(np.exp(np.linspace(np.log(.4),np.log(13),40000)),[.12,.25],objective='snr'); i=r.power.argmax(); print(lab,'best P %.4f depth %.0f ppm SNR %.1f'%(r.period[i],r.depth[i]*1e6,r.power[i]))
print('30min sd ppm',sd*1e6)
