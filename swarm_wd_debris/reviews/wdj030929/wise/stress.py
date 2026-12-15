"""Adversarial tests on WISE astrometry. Use the registered WISE files from wise/."""
import numpy as np, pandas as pd
from predict import compare
from scipy.optimize import minimize
import field_motion as fm, empirical as emp
from pathlib import Path
import inspect
def options(g,delta,origin,sel):
    z=origin-g.vel
    axis=np.array([.029231,.055675]);axis/=np.linalg.norm(axis)
    pupil=g.plane(z+delta)
    def solve(name):
        def obj(p):
            if name=='fixed':v=g.plane(z+p)
            elif name=='moving':v=g.plane(z+p+delta)
            elif name=='mixed':v=g.plane(z+p)*(1.-g.f)+pupil*g.f
            else:raise ValueError(name)
            return -(sel@g.profile(v)[0])
        res=minimize(obj,[0.,0.],method='L-BFGS-B',bounds=[(-3.,3.)]*2,options={'ftol':1.e-10})
        return -res.fun,res.x,res.success,max(abs(res.x))>=2.999
    old,oo,k1,m1=solve('fixed');move,om,k2,m2=solve('moving');blend,ob,k3,m3=solve('mixed')
    return dict(free=move-old,free_mix=move-blend,exact_mix=sel@g.profile(pupil)[0]-blend,
            pE=om[0],pN=om[1],stationaryE=oo[0],stationaryN=oo[1],success=k1 and k2 and k3,boundary=m1 or m2 or m3)
def main():
    ids=pd.read_csv('../local_choice.csv').objid.to_list()
    emp.profiles=emp.learn()
    fm.test=list(dict.fromkeys([*fm.test,*[np.flatnonzero(fm.d['objid']==k).item() for k in ids]]))
    allstamps=fm.stamps()
    byname={r['name']:np.array([r['e'],r['n']]) for r in allstamps[fm.t]}
    rows=[]
    def analyze(i,dd,variant='normal'):
        objid=fm.d['objid'][i];true=i==fm.t
        star=fm.d['ref_id'][i]>0 and not true
        label='target' if true else ('star' if star else 'extended')
        for b in ([1,2] if true else [1]):
            g=fm.model(dd,b,emp.Empirical)
            delta=np.array([byname[n] for n in g.d['name']])
            known=g.vel if star else np.zeros_like(g.vel)
            years=np.array([int(ep[:4]) for ep in g.ep])
            assert any(years==2010) and any(years>=2022)
            early=years==2010;late=years>=2022
            fw=compare(g,delta,early,late,known);rev=compare(g,delta,late,early,known)
            details=options(g,delta,known,np.ones(g.n))
            rows.append(dict(objid=objid,group=label,band=b,aperture=variant,n=len(g.d['name']),w1=fm.f1[i]*3.631,
                   along=fw['along'],across=fw['across'],forward=fw['score'],reverse=rev['score'],
                   edge=fw['edge'] or rev['edge'],ok=fw['ok'] and rev['ok'],**details))
    for i,dd in allstamps.items():analyze(i,dd)
    # Recenter the target stamp on J2016 for all dates, keeping the actual
    # sky coordinates of neighbours and using the original Gaia displacement in byname.
    fm.test=[fm.t]
    src=inspect.getsource(fm.stamps)
    assert src.count('        pos=np.column_stack')==1
    src=src.replace('        pos=np.column_stack','        east[t]=north[t]=0.\n        pos=np.column_stack')
    ns=vars(fm).copy();exec(src,ns)
    fixed=ns['stamps']()[fm.t]
    analyze(fm.t,fixed,'fixed')
    data=pd.DataFrame(rows);data.to_csv('extended.csv',index=False)
    print(data[data.group=='target'].round(3).to_string(index=False))
    ctrl=data[data.group!='target']
    print(ctrl.groupby('group')[['forward','reverse','free','free_mix','exact_mix','along','across']].agg(['min','max']).round(2))
    for k in ('forward','reverse','free','free_mix','exact_mix','along'):
        print(k,'controls >= target',sum(ctrl[k]>=data[k].iloc[0]),'positive',sum(ctrl[k]>0),'maximum',ctrl[k].max(),flush=True)
if __name__=='__main__':main()
