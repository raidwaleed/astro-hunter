"""New W1 exposures. Run in fresh/ after the wise/ reduction."""
import os,sys,csv
from pathlib import Path
from collections import Counter
import pandas as pd,numpy as np
fresh=Path.cwd()
wise=fresh.parent/'wise'
sys.path.insert(0,str(wise))
os.chdir(wise)
import align,empirical as emp,field_motion as fm
from predict import compare
from concurrent.futures import ProcessPoolExecutor
def process(r):
    p=Path('cache')/(Path(r['path']).stem+'.npz')
    if not Path(r['path']).is_file():return 'missing'
    if not p.exists():
        z=align.process(r)
        if not z:return 'rejected'
        np.savez(p,**z)
    return 'used'
def run():
    os.chdir(fresh)
    Path('cache').mkdir(exist_ok=True)
    query=pd.read_csv('exposures.csv')
    assert not set(query.path)&set(pd.read_csv(wise/'exposures.csv').path)
    with ProcessPoolExecutor(2) as pool:
        query['status']=list(pool.map(process,query.to_dict('records')))
    query.to_csv('selection.csv',index=False)
    print(query.groupby(['season','status']).size().unstack(fill_value=0).to_string(),flush=True)
    os.chdir(wise)
    emp.profiles=emp.learn()
    ids=pd.read_csv('../local_choice.csv').objid.to_list()
    fm.test=[np.flatnonzero(fm.d['objid']==k).item() for k in ids]
    old=fm.stamps()
    os.chdir(fresh)
    new=fm.stamps()
    os.chdir(wise)
    byname={r['name']:np.array([r['e'],r['n']]) for r in old[fm.t]+new[fm.t]}
    rows=[]
    for i in fm.test:
        objid=fm.d['objid'][i]
        for comparison in ('new','edges','previous2010','previous2010_edges'):
            if comparison=='new':dd=[r for r in new[i] if 2015<=int(r['ep'][:4])<=2022]
            elif comparison=='edges':dd=[r for r in new[i] if int(r['ep'][:4])==2010 or int(r['ep'][:4])>=2023]
            else:
                start=[r for r in old[i] if r['band']==1 and r['ep'].startswith('2010')]
                end=[r for r in new[i] if (2015<=int(r['ep'][:4])<=2022 if comparison=='previous2010' else int(r['ep'][:4])>=2023)]
                dd=start+end
            if len(dd)<2:continue
            for style in ('Moffat','empirical','sparse'):
                if style=='sparse':
                    nb=fm.nb(i)
                    ind=(fm.d['ref_id'][nb]>0)|(np.maximum(fm.f1[nb],fm.f2[nb])*3.631>=8)
                    samples=[dict(r,others=r['others'][ind]) for r in dd]
                else:samples=dd
                g=fm.model(samples,1,emp.Empirical if style=='empirical' else fm.Fit)
                years=np.array([int(k[:4]) for k in g.ep])
                if comparison=='new':early=years<=2017;late=years>=2020
                else:early=years==2010;late=years!=2010
                if not early.any() or not late.any():continue
                delta=np.array([byname[j] for j in g.d['name']])
                origin=np.zeros_like(g.vel) if i==fm.t else g.vel
                res=compare(g,delta,early,late,origin)
                rows.append(dict(objid=objid,scene=style,subset=comparison,**res))
                if i==fm.t and comparison=='new':
                    print('primary',style,res,flush=True)
    out=pd.DataFrame(rows)
    out.to_csv(fresh/'positions.csv',index=False)
    print(out.loc[out.objid==3536,['scene','subset','n0','n1','along','across','expected','score','mixed','edge','ok']].round(3).to_string(index=False))
    tab=out[(out.scene=='empirical')&(out.subset=='new')]
    print(tab[['objid','along','across','score','edge','ok']].round(3).to_string(index=False),flush=True)
if __name__=='__main__':run()
