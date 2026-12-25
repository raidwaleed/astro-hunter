import requests,os,time,gzip,io
import numpy as np
from astropy.io import fits
from concurrent.futures import ThreadPoolExecutor
def fetch(o,mrs=False):
    p=f"sp/{'m' if mrs else 'l'}{int(o)}.fits.gz"
    if not os.path.exists(p):
        for t in range(4):
            try:
                r=requests.get(f"https://www.lamost.org/dr11/v2.0/{'medcas/' if mrs else ''}spectrum/fits/{int(o)}",timeout=60)
                if r.ok and r.content[:2]==b"\x1f\x8b" : open(p,"wb").write(r.content);break
            except Exception as e: pass
            time.sleep(1+t)
        else: return None
    return p
def many(l,mrs=False,n=5):
    with ThreadPoolExecutor(n) as ex:return list(ex.map(lambda o:fetch(o,mrs),l))
def load(o):
    h=fits.open(f"sp/l{int(o)}.fits.gz");d=h[1].data
    n=d.names; w=d['WAVELENGTH'][0].astype(float);f=d['FLUX'][0].astype(float);iv=d['IVAR'][0].astype(float)
    return w/(1+2.735182e-4+131.4182/w**2+2.76249e8/w**4),f,iv,h[0].header
L={'Hb':(4861.3,25,60,110),'Hg':(4340.5,25,55,95),'HeI4471':(4471.5,12,20,45),'HeI5876':(5875.6,14,25,60),'HeI6678':(6678.2,14,25,55),'HeI4922':(4921.9,8,14,30),'HeII4686':(4685.7,12,20,45),'Ha':(6562.8,25,60,110)}
def ew(w,f,iv,c,hw,a,b):
    m=(abs(w-c)<hw)&(iv>0);k=(abs(w-c)>a)&(abs(w-c)<b)&(iv>0)
    if m.sum()<10 or k.sum()<15:return np.nan,np.nan
    p=np.polyfit(w[k]-c,f[k],1);r=f/np.polyval(p,w-c)
    s=np.std(r[k]);dw=np.gradient(w)
    return np.sum((1-r[m])*dw[m]),s*np.sqrt(np.sum(dw[m]**2))*1.4
