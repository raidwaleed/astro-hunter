# own analysis: numpy chi2 periodogram (floating mean per lightcurve, weights), full range search
import json,numpy as np,sys
def ztf(n):
    j=json.load(open(f'ztf_{n}.json')); out=[]
    for k,o in j.items():
        a=np.array([(p['mjd'],p['mag'],p['magerr']) for p in o['lc']])
        if len(a)<25: continue
        f=o['meta']['filter']; m=np.median(a[:,1]); s=1.4826*np.median(abs(a[:,1]-m))
        g=abs(a[:,1]-m)<5*s
        a=a[g]; y=-(a[:,1]-m)/1.0857
        out.append((k,f,a[:,0],y-y.mean(),np.maximum(a[:,2]/1.0857,0.003)))
    return out
def power(t,y,w,f0,df,nf):
    # weighted LS via recursive rotation, y weighted-mean subtracted; returns chi2 reduction (approx. S2~C2)
    P=np.empty(nf); B=20000
    W=w.sum()
    for i in range(0,nf,B):
        f=f0+df*np.arange(i,min(nf,i+B))
        # trig by chunk: exp(2pi i f t) = exp(2pi i f_i t)*exp(2pi i k df t)
        z=np.exp(2j*np.pi*((f[0]*t)%1)); 
        k=np.arange(len(f))
        E=np.zeros(len(f),complex)
        nb=200
        base=np.exp(2j*np.pi*np.outer(np.arange(nb),df*t))
        for b in range(0,len(f),nb):
            zz=np.exp(2j*np.pi*(((f[b])*t)%1))*(w*y)
            m=min(nb,len(f)-b)
            E[b:b+m]=base[:m]@zz
        P[i:i+len(f)]=2*abs(E)**2/W
    return P
