import numpy as np,sys
from astropy.io import fits
from scipy.optimize import least_squares
c=299792.458
W0=np.array([6564.61,4862.68,4341.68,4102.89,3971.19,3890.15])
hw=np.array([110,110,95,70,50,35.])
def load(f):
    h=fits.open(f);o=[]
    for e in h[5:]:
        d=e.data;o.append((e.name,10**d['LOGLAM'],d['FLUX'].astype(float),np.where(d['AND_MASK']&0,0,d['IVAR']).astype(float),d['SKY'].astype(float),e.header.get('TAI-BEG')))
    return o
def segs(sp,lines):
    S=[]
    for k in lines:
        _,w,f,iv=sp[:4];m=(abs(w-W0[k])<hw[k])&(iv>0);S.append((w[m],f[m],iv[m]))
    return S
def shape(w,k,p,v):
    a1,s1,a2,s2=np.exp(p);x=(w-W0[k]*(1+v/c));return a1/(1+(x/s1)**2)+a2*np.exp(-.5*(x/s2)**2)
# joint: common line shape, per exposure velocity, linear continuum solved analytically
def fit(sps,lines,v0=None,groups=None):
    n=len(sps);S=[segs(s,lines) for s in sps];groups=groups or list(range(n));ng=max(groups)+1
    def res(P,full=False):
        v=P[:ng]*100;r=[]
        for i in range(n):
            for j,k in enumerate(lines):
                w,f,iv=S[i][j];q=P[ng+4*j:ng+4*j+4];y=1-shape(w,k,q,v[groups[i]]);x=(w-W0[k])/hw[k]
                A=np.vstack([y,y*x,y*x*x]).T;sg=np.sqrt(iv);co=np.linalg.lstsq(A*sg[:,None],f*sg,rcond=None)[0]
                r.append(np.clip((f-A@co)*sg,-5,5))
        return np.concatenate(r)
    p0=np.concatenate([np.zeros(ng) if v0 is None else np.array(v0)/100]+[np.log([.25,20,.2,8.]) for _ in lines])
    lo=np.r_[np.full(ng,-12),np.tile(np.log([.005,6,.005,2.5]),len(lines))];hi=np.r_[np.full(ng,12),np.tile(np.log([.7,80,.6,20]),len(lines))]
    R=least_squares(res,p0,bounds=(lo,hi),x_scale=.3,max_nfev=80)
    C=np.linalg.pinv(R.jac.T@R.jac)*max(1,2*R.cost/len(R.fun));return R.x[:ng]*100,np.sqrt(np.diag(C)[:ng])*100,2*R.cost,len(R.fun)
if __name__=='__main__':
    E=load('spec/full-spec-109074-60621-63050395805859940.fits')+load('spec/full-spec-109074-60622-63050395805859940.fits')
    for e in E:
        w,f,iv,s=e[1:5];m=(w>4400)&(w<4800);print(e[0],e[5]/86400-0,'S/N/pix',np.median(f[m]*np.sqrt(iv[m])))
    for nm,L in [('all',[0,1,2,3,4,5]),('blue',[1,2,3,4,5]),('Ha',[0]),('Hb',[1]),('Hg',[2]),('Hd',[3]),('He+H8',[4,5]),('Hb+Hg',[1,2]),('Hd+',[3,4,5])]:
        v,e,x,n=fit(E,L);v2,e2,x2,_=fit(E,L,groups=[0,0,1,1]);v1,e1,x1,_=fit(E,L,groups=[0]*4)
        print(nm,np.round(v),np.round(e),'| night',np.round(v2),np.round(e2),'diff',round(v2[1]-v2[0]),'+-',round(np.hypot(*e2)),'| dchi2 const->2v',round(x1-x2,1),'chi2',round(x2),n,flush=True)
