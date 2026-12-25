from refit import *
from scipy.optimize import least_squares
d=load('dl/1003926.json'); o=parse('C/1951 G2'); n=9
def ngf(kind,A):
    b=[G0,4.6142,2.15,5.093,2.808,0.] if kind=='W' else [1.,0.,2.,0.,1.,0.]
    return lambda v: np.r_[np.r_[A,np.zeros(3-len(A))],b]
st=np.array([1e-6,1e-6,1e-3,1e-4,1e-4,1e-5]); st2=np.array([3e-5,1e-4,1e-2,1e-3,1e-3,1e-4])
def fitw(sg,target=None,ng=ngf('W',[0,0,0]),mask=None):
    m=np.ones(n,bool) if mask is None else mask
    def f(x):
        p=d['el']+x*st2; r=model(p,d['ep'],o,ng); W=np.r_[m/sg,m/sg]; v=r*W
        if target is not None: v=np.r_[v,(invA(go(p,d['ep'],ng([]))[0])*1e6-target)/.05]
        return v
    S=least_squares(f,np.zeros(6),x_scale='jac',diff_step=1e-4,xtol=1e-12,ftol=1e-12,gtol=1e-12,max_nfev=60)
    p=d['el']+S.x*st2; C=np.linalg.pinv(S.jac.T@S.jac)
    g=lambda x:invA(go(d['el']+x*st2,d['ep'],ng([]))[0])*1e6
    a=g(S.x); gr=np.array([(g(S.x+np.eye(6)[k]*1e-3)-g(S.x-np.eye(6)[k]*1e-3))/2e-3 for k in range(6)])
    return a,np.sqrt(gr@C@gr),2*S.cost,model(p,d['ep'],o,ng)
for lab,s in [('1950:5 1951:2 1952:1.5',[5]*3+[2]*3+[1.5]*3),('10/3/3',[10]*3+[3]*3+[3]*3)]:
    s=np.array(s,float); s=np.r_[s]; order=np.argsort(o['tdb']); print([round(x) for x in o['tdb']-2433000])
    a,e,c,r=fitw(s); print(lab,'orig %.0f +- %.0f chi2 %.2f'%(a,e,c),flush=True)
    for t in (0,40,100):
        a,e,c,r=fitw(s,t); print('   forced',t,'chi2 %.2f'%c,np.round(r.reshape(2,-1),1).tolist(),flush=True)
s=np.array([5]*3+[2]*3+[1.5]*3,float)
for kind,A in [('W',[1e-8,0,0]),('W',[1e-7,0,0]),('W',[1e-7,2e-8,0]),('W',[1e-6,0,0]),('C',[1e-8,0,0]),('C',[1e-7,0,0]),('C',[1e-8,1e-8,0]),('C',[1e-8,-1e-8,0])]:
    a,e,c,r=fitw(s,None,ngf(kind,A)); print(kind,A,'orig %.0f +- %.0f chi2 %.2f'%(a,e,c),flush=True)
m=np.ones(9,bool); m[:3]=False; a,e,c,r=fitw(s,None,mask=m); print('no 1950: %.0f +- %.0f'%(a,e),np.round(r.reshape(2,-1)[:,:3],0).tolist())
