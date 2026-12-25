import numpy as np
from astropy.io import fits
from scipy.optimize import least_squares
from astropy.time import Time
C=299792.458; L=np.array([6564.61,4862.68,4341.68,4102.89,3971.2])
def load(d): w=10**np.asarray(d['loglam'],float); return w,np.asarray(d['flux'],float),np.asarray(d['ivar'],float)
def prof(w,v,p,k):
    a,s,g=p; x=(w-L[k]*(1+v/C)); return 1-a[k]*(.4*np.exp(-.5*(x/s)**2)+.6/(1+(x/g)**2))
def seg(D,lines):
    out=[]
    for w,f,iv in D:
        o=[]
        for k in lines:
            h=[160,130,100,75,50][k]; q=(abs(w-L[k])<h)&(iv>0); o.append((w[q],f[q],iv[q],k))
        out.append(o)
    return out
def fit(D,lines=(0,1,2,3)):
    S=seg(D,lines); nl=len(lines)
    def mod(x):
        v=x[:len(S)]; a=np.zeros(5); a[list(lines)]=x[len(S):len(S)+nl]; s,g=np.exp(x[len(S)+nl:]); r=[]
        for i,o in enumerate(S):
            for w,f,iv,k in o:
                m=prof(w,v[i],(a,s,g),k); t=(w-w.mean())/100; A=np.c_[m,m*t,m*t*t]; e=np.sqrt(iv); c=np.linalg.lstsq(A*e[:,None],f*e,rcond=None)[0]; r.append((f-A@c)*e)
        return np.concatenate(r)
    best=None
    for g0 in (15,30):
        z=least_squares(mod,np.r_[np.zeros(len(S)),np.full(nl,.4),np.log([6,g0])],x_scale=np.r_[np.full(len(S),50),np.full(nl+2,.2)],loss='soft_l1',f_scale=3)
        if best is None or z.cost<best.cost: best=z
    cov=np.linalg.pinv(best.jac.T@best.jac); n=len(best.fun); return best.x[:len(S)],np.sqrt(np.diag(cov))[:len(S)],2*best.cost/n
if __name__=='__main__':
    D=[];
    for m in (60621,60622):
        h=fits.open(f'dl/spec/full-93024263-{m}.fits'); print(m,[x.name for x in h]); D.append(load(h[1].data))
        for x in h[1:]:
            if x.name.startswith('MJD_EXP') or 'EXP' in x.name: print(x.name,x.header.get('TAI-BEG'),x.header.get('EXPTIME'))
        a=h['SPALL'].data; print({k:a[k][0] for k in ('MJD','FIBERID_LIST','SN_MEDIAN_ALL','XCSAO_RV','NEXP','EXPTIME','TAI_LIST','CLASS','ZWARNING','OBJTYPE','PROGRAMNAME','FIRSTCARTON') if k in a.names})
    for ln in [(0,1,2,3),(0,),(1,),(2,3)]: v,e,c=fit(D,ln); print('lines',ln,'v',v.round(0),'+-',e.round(0),'dv',round(v[1]-v[0]),'rchi2',round(c,2))
