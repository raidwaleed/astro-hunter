import glob,sys,numpy as np
from astropy.io import fits
from astropy.timeseries import LombScargle
for k in map(int,sys.argv[1:]):
    for col in('SAP_FLUX','PDCSAP_FLUX'):
        T,F=[],[]; seg=[]
        for i,f in enumerate(sorted(glob.glob(f'lc/{k}/*.fits'))):
            with fits.open(f) as h: d=h[1].data; cr=h[1].header.get('CROWDSAP'); t=np.array(d['TIME'],float);y=np.array(d[col],float);m=np.isfinite(t+y)&(d['SAP_QUALITY']==0)
            t,y=t[m],y[m]; y=y/np.median(y)-1
            if len(t)<300: continue
            c=np.polyfit(t-t.mean(),y,1); y=y-np.polyval(c,t-t.mean())
            n=24; q=len(t)//n; T.append(t[:q*n].reshape(q,n).mean(1)); F.append(y[:q*n].reshape(q,n).mean(1)); seg.append((round(cr,3) if cr else None))
        t=np.concatenate(T);y=np.concatenate(F)*1e6
        P=np.exp(np.linspace(np.log(10),np.log(250),6000)); p=LombScargle(t,y).power(1/P); s=p.copy(); pk=[]
        for _ in range(4): i=s.argmax(); pk.append((round(P[i],1),round(s[i],3))); s[abs(np.log(P/P[i]))<.08]=0
        h=len(T)//2; hh=[]
        for A,B in((T[:h],F[:h]),(T[h:],F[h:])):
            pp=LombScargle(np.concatenate(A),np.concatenate(B)).power(1/P); hh.append((round(P[pp.argmax()],1),round(pp.max(),3)))
        print(k,col,'std ppm',int(y.std()),'peaks',pk,'halves',hh,'crowd',min(seg),max(seg))
