"""From wise/, run python3 predict.py after align.py. Fit early positions and predict late seasons."""
import align,field_motion as fm,empirical as emp
import numpy as np,pandas as pd
from scipy.optimize import minimize
import csv
from pathlib import Path
# A fixed position is static for the target and follows each control's real Gaia track.
# The extra vector is the target's Gaia motion, including annual parallax.
def compare(g,delta,base,late,origin,model='plain'):
    early=base[g.ix]; future=late[g.ix]
    mean=delta[early].mean(0); pred=delta[future].mean(0)-mean
    shifted=delta-mean
    zero=origin-g.vel
    def gain(p,track=0.,mixture=False):
        v=g.plane(zero+p+track*shifted)
        if mixture:v=v*(1.-g.f)+g.f*g.plane(zero+delta)
        return g.profile(v)[0]
    def opt(bins,track=0.,mixture=False,start=(0.,0.)):
        fit=minimize(lambda p:-gain(p,track,mixture)@bins,start,method='L-BFGS-B',bounds=[(-3.,3.)]*2,options={'ftol':1.e-11})
        return fit.x,float(-fit.fun),fit.success
    p0,s0,ok0=opt(base)
    pm,sm,okm=opt(base,1.,False,p0)
    p1,s1,ok1=opt(late)
    ds=(gain(pm,1.)-gain(p0))@late
    from0=(gain(p0,1.)-gain(p0))@late
    pbg,_,okb=opt(base,0.,True,p0)
    mix=(gain(pm,1.)-gain(pbg,0.,True))@late
    dm=p1-p0
    axis=np.array([.029231,.055675]); axis/=np.linalg.norm(axis)
    perp=np.array([-axis[1],axis[0]])
    return dict(n0=int(early.sum()),n1=int(future.sum()),E0=p0[0],N0=p0[1],E1=p1[0],N1=p1[1],
          E=dm[0],N=dm[1],along=dm@axis,across=dm@perp,expE=pred[0],expN=pred[1],expected=pred@axis,expected_across=pred@perp,
          score=ds,same_start=from0,mixed=mix,early_improvement=s0,late_improvement=s1,
          ok=bool(ok0 and okm and ok1 and okb),edge=max(np.max(abs(p)) for p in [p0,p1,pm,pbg])>=2.999)
def main():
    ids=pd.read_csv('../local_choice.csv').objid.to_list()
    fm.test=[np.flatnonzero(fm.d['objid']==k).item() for k in ids]
    assert fm.test[0]==fm.t
    assert {r['path'] for r in csv.DictReader(open('selection.csv')) if r['status']=='used'}=={'raw/'+p.stem+'.fits' for p in Path('cache').glob('*.npz')}
    emp.profiles=emp.learn()
    allstamps=fm.stamps()
    byname={r['name']:np.array([r['e'],r['n']]) for r in allstamps[fm.t]}
    rows=[]; yearly=[]
    for i,dd in allstamps.items():
        objid=fm.d['objid'][i]
        for b in [1,2]:
            for style in ['Moffat','empirical','sparse']:
                if style=='sparse':
                    nb=fm.nb(i)
                    ind=(fm.d['ref_id'][nb]>0)|(np.maximum(fm.f1[nb],fm.f2[nb])*3.631>=8)
                    stamps=[dict(r,others=r['others'][ind]) for r in dd]
                else:stamps=dd
                g=fm.model(stamps,b,emp.Empirical if style=='empirical' else fm.Fit)
                e=g.ep.astype(str)
                assert len(e)==10,(e,objid)
                years=np.array([int(k[:4]) for k in e]); month=np.array([int(k[-2:]) for k in e])
                delta=np.array([byname[j] for j in g.d['name']])
                origin=np.zeros_like(g.vel) if i==fm.t else g.vel
                for name,early,late in [('both',years==2010,years>=2022),('May',(years==2010)&(month==5),(years>=2022)&(month==5)),('Nov',(years==2010)&(month==11),(years>=2022)&(month==11)),('through2014',years<=2014,years>=2022)]:
                    res=compare(g,delta,early,late,origin)
                    rows.append(dict(objid=objid,band=b,scene=style,subset=name,**res))
                    if i==fm.t and name=='both':print(objid,b,style,'obs, pred, score',np.round([res[k] for k in ['E','N','expE','expN','score']],3),flush=True)
                if i==fm.t and style in ('Moffat','empirical'):
                    for iy in np.unique(years[years>2010]):
                        res=compare(g,delta,years==2010,years==iy,origin)
                        yearly.append(dict(objid=objid,band=b,scene=style,year=iy,**res))
    data=pd.DataFrame(rows);data.to_csv('positions.csv',index=False)
    pd.DataFrame(yearly).to_csv('by_year.csv',index=False)
    result=[]
    for (b,scene,subset),q in data.groupby(['band','scene','subset']):
        z=q.loc[q.objid==3536].iloc[0];others=q[q.objid!=3536]
        stable=others[others.ok&~others.edge]
        r=dict(band=b,scene=scene,subset=subset,number=len(others),stable=len(stable),all_score_ge_target=int((others.score>=z.score).sum()),
           score=z.score,score_mix=z.mixed,worst_ctrl=others.score.max(),edge=z.edge,ok=z.ok)
        for k in ['along','across']:
            r[k]=z[k];r['median_'+k]=others[k].median()
            r['stable_median_'+k]=stable[k].median()
            r['adj_'+k]=z[k]-others[k].median()
            r['scatter_'+k]=1.4826*np.median(np.abs(others[k]-others[k].median()))
        r['expected']=z.expected;r['expected_across']=z.expected_across
        result.append(r)
    pd.DataFrame(result).to_csv('summary.csv',index=False)
if __name__=='__main__':main()
