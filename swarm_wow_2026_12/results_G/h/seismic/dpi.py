import numpy as np,sys,json
from ps import *
import pandas as pd
from scipy.ndimage import gaussian_filter1d
a=pd.read_pickle('master.pkl').drop_duplicates('KIC').set_index('KIC')
def meas_dnu(f,p,nm,d0):
    df=f[1]-f[0]; s=0.66*nm**.88; w=(f>nm-s)&(f<nm+s); g=np.exp(-.5*((f-nm)/(s/2.35))**2)
    x=p[w]*0+gaussian_filter1d(p,0.1/df)[w]; x=np.minimum(x,np.percentile(x,99.7))
    x=(x-x.mean())*np.hanning(w.sum()); n=len(x); ac=np.fft.irfft(abs(np.fft.rfft(x,2*n))**2)[:n]/np.sum(x*x)
    ac=gaussian_filter1d(ac,.02*d0/df); lag=np.arange(n)*df; m=(lag>.7*d0)&(lag<1.35*d0); i=np.argmax(np.where(m,ac,-9)); return lag[i],ac[i]
def eps_fit(f,p,nm,D):
    # epsilon by summed comb of l=0 and l=2 with curvature
    s=0.66*nm**.88; df=f[1]-f[0]; best=(0,);al=0.015*D**-.32
    ps=gaussian_filter1d(np.minimum(p,np.percentile(p[(f>nm-s)&(f<nm+s)],99.5)),0.02*D/df); 
    for DD in np.linspace(D*.985,D*1.015,41):
        nmx=nm/DD
        for e in np.linspace(.6,1.6,101):
            n=np.arange(int(nmx)-3,int(nmx)+4); v=DD*(n+e+al/2*(n-nmx)**2)
            c=np.interp(v,f,ps).sum()+.7*np.interp(v-.121*DD-.035,f,ps).sum()
            if c>best[0]: best=(c,DD,e)
    return best[1],best[2],al
def stretch(f,p,nm,D,e,al,grid,q=.13,kill=True):
    s=0.66*nm**.88*.9; nmx=nm/D
    m=(f>nm-s)&(f<nm+s); fr=f[m]; pr=p[m]
    n=np.arange(int(nmx)-7,int(nmx)+8); v0=D*(n+e+al/2*(n-nmx)**2); v1=v0+D*(.5-.0)+.0*D - .00
    k=np.array([np.argmin(abs(v1-x)) for x in fr]); d1=fr-v1[k]
    phase=((fr/D-e-al/2*((fr/D)-nmx)**2)%1); 
    use=(phase>.17)&(phase<.83)
    out=[]
    fr,pr,d1=fr[use],np.minimum(pr[use],np.percentile(pr[use],99.8)),d1[use]
    top=np.argsort(pr)[-2500:]; fr,pr,d1=fr[top],pr[top],d1[top]
    thp=np.pi*d1/D
    thg=np.arctan(np.tan(thp)/q); w=pr*np.exp(-2j*thg)
    x=1e6/fr
    for G in np.array_split(1/np.asarray(grid),20): out.append(abs(np.exp(2j*np.pi*np.outer(G,x))@w)**2/np.sum(pr**2))
    return np.concatenate(out)
if __name__=='__main__':
    for k in map(int,sys.argv[1:]):
        r=a.loc[k]; nm=r.lNu if r.lNu==r.lNu else (r.Numax if r.Numax==r.Numax else r.yNu); d0=r.DNu if r.DNu==r.DNu else r.yDn
        t,y=load(k,win=2.0 if nm>60 else 6); f,p=psd(t,y,max(1,nm*.3),min(283,nm*1.9))
        D,ac=meas_dnu(f,p,nm,d0); D2,e,al=eps_fit(f,p,nm,D)
        g=np.arange(50,130,.03) if r.EvolSt!='RC' else np.arange(120,400,.1)
        best=None
        for q in ((.08,.12,.16,.22) if r.EvolSt!='RC' else (.15,.25,.35)):
            for de in (-.03,0,.03):
                s=stretch(f,p,nm,D2,e+de-.02,al,g,q=q); i=s.argmax()
                if best is None or s[i]>best[0]: best=(s[i],g[i],q,de,s)
        s=best[4]; pk=[]; ss=s.copy()
        for _ in range(4):
            i=ss.argmax(); pk.append((round(g[i],2),round(ss[i],1))); ss[abs(g-g[i])<(1.0 if r.EvolSt!='RC' else 5)]=0
        print(k,r.EvolSt,'numax_in %.1f'%nm,'Dnu %.3f (acf %.3f %.2f; cat %.3f) eps %.2f'%(D2,D,ac,d0,e),'cat DPi li %.2f vr %.1f'%(r.lDP,r.vDP),'q',best[2],'peaks',pk,flush=True)
