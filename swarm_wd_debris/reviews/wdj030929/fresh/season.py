"""Post-hoc seasonal stress test and comparison field on the extra WISE images."""
from recheck import *
def calculate():
    os.chdir(wise)
    ids=pd.read_csv('../local_choice.csv').objid.to_list()
    fm.test=list(dict.fromkeys([*fm.test,*[np.flatnonzero(fm.d['objid']==k).item() for k in ids]]))
    emp.profiles=emp.learn()
    os.chdir(fresh)
    new=fm.stamps()
    os.chdir(wise)
    byname={r['name']:np.array([r['e'],r['n']]) for r in new[fm.t]}
    rows=[]
    for i in fm.test:
        objid=fm.d['objid'][i]
        star=fm.d['ref_id'][i]>0 and i!=fm.t
        label='target' if i==fm.t else ('star' if star else 'extended')
        dd=[r for r in new[i] if 2015<=int(r['ep'][:4])<=2022]
        g=fm.model(dd,1,emp.Empirical)
        delta=np.array([byname[n] for n in g.d['name']])
        origin=g.vel if star else np.zeros_like(g.vel)
        years=np.array([int(k[:4]) for k in g.ep])
        month=np.array([int(k[-2:]) for k in g.ep])
        early=years<=2017; late=years>=2020
        subsets={'all':np.ones(g.n,bool),'May':month==5,'May_no2022':(month==5)&(years<2022),'November':month==11,'omit2022':years<2022}
        if i==fm.t:subsets.update({'omit_'+s:g.ep!=s for s in g.ep})
        for lab,sel in subsets.items():
            if not (any(sel&early) and any(sel&late)):continue
            res=compare(g,delta,early&sel,late&sel,origin)
            rows.append(dict(objid=objid,group=label,test=lab,**res))
    df=pd.DataFrame(rows);df.to_csv(fresh/'season_sensitivity.csv',index=False)
    for tag in ['all','May','May_no2022','November','omit2022']:
        a=df[df.test==tag];ctrl=a[a.group!='target'];target=a[a.group=='target'].iloc[0]
        print(tag,'N control, as high score, parallel median, across median, at boundaries',len(ctrl),(ctrl.score>=target.score).sum(),round(ctrl.along.median(),3),round(ctrl.across.median(),3),ctrl.edge.sum())
    print(df[df.group=='target'][['test','n0','n1','along','across','expected','score','edge']].round(3).to_string(index=False))
if __name__=='__main__':calculate()
