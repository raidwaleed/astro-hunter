"""Can one excess position account for W1 and W2? These are differences in weighted residual sums only."""
import numpy as np,pandas as pd
from scipy.optimize import minimize
import field_motion as fm, empirical as emp
def common(gs,scale):
    zero=[g.plane([0.,0.]) for g in gs]
    def vals(p,move):
        qs=[]
        for g,wd in zip(gs,zero):
            h=g.f*scale
            v=h*wd+(1-h)*g.plane(p if move else p-g.vel)
            qs.append(g.profile(v)[0].sum())
        return np.array(qs)
    tie=vals(np.zeros(2),True)
    out=[]
    for ind,desc in [(0,'W1'),(1,'W2'),(None,'joint')]:
        weight=np.ones(2) if ind is None else np.eye(2)[ind]
        best=[]
        for moving in [0,1]:
            fit=minimize(lambda p: -vals(p,moving)@weight,[0.,0.],method='L-BFGS-B',bounds=[(-3.,3.)]*2,options={'ftol':1.e-11})
            assert fit.success and max(abs(fit.x))<2.999
            best.append((fit.x,vals(fit.x,moving)))
        (p0,v0),(p1,v1)=best
        out.append(dict(band=desc,scale=scale,exact_minus_static=(tie-v0)@weight,free_minus_static=(v1-v0)@weight,
            free_minus_exact=(v1-tie)@weight,staticE=p0[0],staticN=p0[1],movingE=p1[0],movingN=p1[1],
            exact_W1=(tie-v0)[0] if ind!=1 else None,exact_W2=(tie-v0)[1] if ind!=0 else None))
    return out
if __name__=='__main__':
    fm.test=[fm.t]
    emp.profiles=emp.learn()
    dd=fm.stamps()[fm.t]
    rows=[]
    for name,cls in [('empirical',emp.Empirical),('Moffat',fm.Fit)]:
        for f in [0.,.5,1.,1.5,2.]:
            gs=[fm.model(dd,b,cls) for b in (1,2)]
            rows.extend([dict(scene=name,**r) for r in common(gs,f)])
    a=pd.DataFrame(rows)
    a.to_csv('bandtest.csv',index=False)
    print(a[(a.scale==1.)|(a.band=='joint')].round(4).to_string(index=False))

