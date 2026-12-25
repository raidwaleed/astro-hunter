import numpy as np,pandas as pd
AU_D=0.0057755183
def prep(o):
    o=o[(o.g_flux>0)&o.g_mag.notna()].sort_values('epoch').copy()
    e=2.5/np.log(10)*o.g_flux_error/o.g_flux
    o['err']=e
    G=o[['x_gaia','y_gaia','z_gaia']].values   # sun->gaia (bary approx)
    R=np.linalg.norm(G,axis=1)
    ra,de=np.radians(o.ra.values),np.radians(o.dec.values)
    u=np.c_[np.cos(de)*np.cos(ra),np.cos(de)*np.sin(ra),np.sin(de)]
    al=o.phase_angle.values
    ce=-(G*u).sum(1)/R; el=np.arccos(np.clip(ce,-1,1))
    D=R*np.sin(np.pi-el-al)/np.sin(al)
    rv=G+u*D[:,None]; r=np.linalg.norm(rv,axis=1)
    b=u+rv/r[:,None]; b/=np.linalg.norm(b,axis=1)[:,None]
    eps=np.radians(23.4392911)
    y=b[:,1]*np.cos(eps)+b[:,2]*np.sin(eps); z=-b[:,1]*np.sin(eps)+b[:,2]*np.cos(eps)
    o['lam']=np.arctan2(y,b[:,0]); o['bet']=np.arcsin(z)
    o['t']=o.epoch-D*AU_D
    o['mr']=o.g_mag-5*np.log10(r*D)
    o['D']=D; o['r']=r; o['adeg']=np.degrees(al)
    return o
import ctypes
_l=ctypes.CDLL('/tmp/claude-0/s/703135925861/scratchpad/wow/h/fastspin/libscan.so')
_d=np.ctypeslib.ndpointer(np.float64); _f=np.ctypeslib.ndpointer(np.float32)
_l.scan.argtypes=[ctypes.c_int,_d,_d,_f,_f,_f,ctypes.c_double,ctypes.c_double,ctypes.c_long,_f]; _l.scan.restype=None
SYS=0.03
def ortho(p,y=None):
    y=p.g_mag_reduced.values if y is None else y
    w=1/(p.err.values**2+SYS**2); w=w/w.sum()
    a=p.adeg.values; a=a-(w*a).sum(); a/=np.sqrt((w*a*a).sum())
    y=y-(w*y).sum(); y=y-(w*y*a).sum()*a
    return w,a,y
def clip(p):
    for _ in range(3):
        w,a,y=ortho(p); s=1.4826*np.median(abs(y-np.median(y)))
        k=abs(y-np.median(y))<max(4.5*s,0.25)
        if k.all(): break
        p=p[k]
    return p
F0,F1=0.5,192.0   # frequency of the double-peaked signal = 2 f_rot, c/d
def search(p,y=None,F0=F0,F1=F1):
    w,a,y=ortho(p,y); t=p.t.values-p.t.mean(); T=np.ptp(t); df=1/(4.5*T); nf=int((F1-F0)/df)
    R=[]
    for s in (1,-1):
        o=np.empty(nf,np.float32)
        _l.scan(len(t),t.copy(),(-2*s*p.lam.values).copy(),w.astype('f4'),y.astype('f4'),a.astype('f4'),F0,df,nf,o); R.append(o)
    f=F0+df*np.arange(nf); rms=np.sqrt((w*y*y).sum())
    return f,np.array(R),rms
def peaks(f,R,k=8,sep=0.02):
    M=R.max(0); out=[]; M=M.copy()
    df=f[1]-f[0]; q=int(sep/df)
    for _ in range(k):
        i=int(M.argmax()); out.append((f[i],float(M[i]),1 if R[0,i]>=R[1,i] else -1)); M[max(0,i-q):i+q+1]=0
    return out
def lp(r2,n):  # log10 single-trial p, 2 of n-4 dof
    return (n-4)/2*np.log10(max(1e-12,1-r2))
