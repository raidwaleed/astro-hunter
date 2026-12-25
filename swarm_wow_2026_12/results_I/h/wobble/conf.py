# physical + coherence tests for a list: circular-orbit check, literature-free
import sys; from look import *
def circ(o,P):
    """fit circular 3D photocentre orbit (4 par: amp, pole(2), phase) vs free 6-par; returns chi2 & amp"""
    from scipy.optimize import least_squares
    p,C,_=fitP(o,P); A,B=p[:3],p[3:6]; cph,sph=np.cos(2*np.pi*(o['t']-o['t'].mean())/P),np.sin(2*np.pi*(o['t']-o['t'].mean())/P)
    def vec(x):
        a,l,b,q=x; zx=np.array([-np.sin(l),np.cos(l),0]); zy=np.array([-np.sin(b)*np.cos(l),-np.sin(b)*np.sin(l),np.cos(b)])
        return a*(np.cos(q)*zx+np.sin(q)*zy),a*(-np.sin(q)*zx+np.cos(q)*zy)
    def res(x):
        a,b=vec(x[:4]); return (o['y']-(o['u']@a)*cph-(o['u']@b)*sph-x[4]*o['s'])/o['sig']
    best_=None; rng=np.random.default_rng(0)
    for k in range(24):
        x0=np.r_[max(np.linalg.norm(A),1e-3),rng.uniform(0,6.28),np.arcsin(rng.uniform(-1,1)),rng.uniform(0,6.28),p[6]]
        s=least_squares(res,x0,x_scale=[1,1,1,1,1]); 
        if best_ is None or s.cost<best_.cost: best_=s
    r0=o['y']-o['s']*((o['y']*o['s']/o['sig']**2).sum()/((o['s']/o['sig'])**2).sum())
    c0=((r0/o['sig'])**2).sum(); W=np.c_[o['u']*cph[:,None],o['u']*sph[:,None],o['s']]; c6=(((o['y']-W@p)/o['sig'])**2).sum()
    x=best_.x; er=np.sqrt(np.diag(np.linalg.pinv(best_.jac.T@best_.jac))*2*best_.cost/(len(o['t'])-5))
    return c0,c6,2*best_.cost,x,er
if __name__=='__main__':
    for n in sys.argv[1:]:
        n=int(n); o,d=load(n); f,c,c0=scan(o); b=best(f,c,c0,len(o['t'])); c0,c6,c4,x,er=circ(o,b[0]); 
        print(n,'P %.4f'%b[0],'chi2 none %.0f, free ellipse %.0f, circular %.0f'%(c0,c6,c4),'amp %.2f+-%.2f km'%(abs(x[0]),er[0]),'equatorial pole lon %.0f lat %.0f'%(np.degrees(x[1])%360,np.degrees(x[2])))
