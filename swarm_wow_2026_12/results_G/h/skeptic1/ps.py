import numpy as np,glob,sys
from astropy.io import fits
def psd(kic,sel=None):
    T=[];Y=[]
    for i,f in enumerate(sorted(glob.glob(f'lc/kplr{kic:09d}*_llc.fits'))):
        if sel and i not in sel: continue
        d=fits.open(f)[1].data; g=(d['SAP_QUALITY']==0)&np.isfinite(d['PDCSAP_FLUX']); t=np.array(d['TIME'][g],float); y=np.array(d['PDCSAP_FLUX'][g],float)
        if len(t)<200: continue
        # high-pass 2 d running mean
        n=int(3/0.02043); k=np.ones(n)/n; b=np.convolve(np.pad(y,n//2,'edge'),k,'same')[n//2:n//2+len(y)]; r=(y/b-1)*1e6
        s=1.4826*np.median(np.abs(r-np.median(r))); q=np.abs(r)<5*s; T.append(t[q]);Y.append(r[q])
    t=np.concatenate(T);y=np.concatenate(Y); dt=0.0204337; k=np.rint((t-t[0])/dt).astype(int); n=k.max()+1; N=2**19
    x=np.bincount(k,y-y.mean(),minlength=n); F=np.abs(np.fft.rfft(x,N))**2; f=np.fft.rfftfreq(N,dt)*1e6/86400
    P=F/len(t)*2*dt*86400/1e6; return f,P,len(t)*dt
if __name__=='__main__':
    kic=int(sys.argv[1]); f,P,T=psd(kic); np.savez(f'ps_{kic}.npz',f=f,P=P,T=T); print('eff d',T,'df',f[1])
    # background fit in log bins
    g=(f>8)&(f<275); lb=np.geomspace(8,275,140); i=np.digitize(f[g],lb); X=np.array([[f[g][i==j].mean(),P[g][i==j].mean()] for j in range(1,140) if (i==j).sum()>5]).T
    from scipy.optimize import least_squares
    eta=lambda v:np.sinc(v/283.2/2*1.0)**2
    def mod(p,v): 
        a1,b1,a2,b2,w,h,nm,s=p; return np.exp(w)+eta(v)*(np.exp(a1)/(1+(v/np.exp(b1))**4)+np.exp(a2)/(1+(v/np.exp(b2))**4)+np.exp(h)*np.exp(-(v-nm)**2/2/s**2))
    nm0=float(sys.argv[2])
    p0=[np.log(X[1][:10].mean()),np.log(nm0*.25),np.log(X[1][:10].mean()/4),np.log(nm0*.9),np.log(X[1][-8:].mean()/2),np.log(X[1].max()/50),nm0,nm0*.12]
    r=least_squares(lambda p:np.log(X[1]/np.maximum(mod(p,X[0]),1e-9)),p0,loss='soft_l1'); print('numax %.1f sigma %.1f'%(r.x[6],r.x[7]),'err',np.sqrt(np.diag(np.linalg.pinv(r.jac.T@r.jac))*2*r.cost/130)[6].round(2),'bg',np.exp(r.x[:5]).round(2))
    bg=mod([*r.x[:5],-50,nm0,10],f); S=P/bg; np.savez(f'ps_{kic}.npz',f=f,P=P,T=T,S=S)
