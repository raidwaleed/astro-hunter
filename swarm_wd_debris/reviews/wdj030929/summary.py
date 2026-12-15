"""Summarize at fixed choices, with blocked and idealized checks. From the audit directory."""
from geometry import pd,np,grid,mid,pm
from scipy.special import ndtr
from pathlib import Path
from astropy.time import Time
from select_holdout import choose,ident
import csv
assert list(csv.reader(open('frames.csv')))[1:]==[list(x) for x in choose()]
a=pd.read_csv('original.csv'); b=pd.read_csv('individual.csv')
a=a[a.status=='OK']; b=b[b.status=='OK']
mjd1=pd.read_csv('original.csv').mjd.to_numpy()
b=b.copy()
b['hours_from_first']=np.abs(b.mjd.to_numpy()[:,None]-mjd1).min(axis=1)*24
b[['frame','mjd','hours_from_first']].to_csv('time_overlap.csv',index=False)
d=pd.concat([a,b],ignore_index=True)
labels=['first','hold']
geom=pd.concat([pd.read_csv(k+'_geometry.csv') for k in labels],ignore_index=True)
assert (d.frame==geom.frame).all()
surface=np.concatenate([np.load(k+'_surface.npy') for k in labels])
local=pd.concat([pd.read_csv(k+'_local.csv') for k in labels],ignore_index=True)
local['source']=np.where(local.frame.str.startswith('h'),'hold','first')
alllocal=local.groupby(['objid','source']).delta.sum().unstack()
alllocal['both']=alllocal.sum(axis=1)
for var in ['sep','w1']:alllocal[var]=local.groupby('objid')[var].first()
for sample in ('first','hold'):alllocal[sample+'_N']=local[local.source==sample].groupby('objid').size()
alllocal=alllocal.sort_values('sep')
alllocal.to_csv('local_results.csv')
print('Field controls',alllocal.round(2).to_string())
isfirst=d.frame.str.startswith('d').to_numpy(); keep=~isfirst
rows=[];dirs=[];peaks=[];summaries=[];times=[];sims=[]
rng=np.random.default_rng(830204)
def sim(label,kind,g,stat):
    corr=g['corr'+{'old':'','mix':'_mix','center':'_center'}[kind]].to_numpy()
    # For the control centered at 2025.8, approximate its S/N by the moving S/N.
    S0=g[{'old':'sn_old','mix':'sn_mix','center':'sn_move'}[kind]].to_numpy()
    S1=g.sn_move.to_numpy()
    within=np.sqrt(np.maximum(1-corr*corr,0))
    for truth,S,sgn in [('alternative',S0,1),('moving',S1,-1)]:
        scores=[]
        for _ in range(20):
            z=S+rng.standard_normal((1000,len(g)))
            y=corr*z+within*rng.standard_normal(z.shape)
            scores.extend(sgn*((y-z)*(y+z)).sum(axis=1))
        scores=np.array(scores)
        mu= -sgn*sum((S*within)**2)
        sd=2*np.sqrt(sum((1+S*S)*(within**2)))
        assert abs(scores.mean()-mu)<.04*sd and abs(scores.std()-sd)<.04*sd
        sims.append(dict(sample=label,baseline=kind,truth=truth,N=len(scores),score=stat,mean=mu,sd=sd,
                frac_ge_data=(scores>=stat).mean(),frac_positive=(scores>0).mean(),
                q025=np.quantile(scores,.025),median=np.median(scores),q975=np.quantile(scores,.975)))
def summary(label,sel):
    df=d.loc[sel];g=geom.loc[sel];ls=surface[sel].sum(axis=0)
    if not len(df):return
    delta=g.old_delta.sum()
    angles=df.filter(regex='^turn_').sum()
    dirs.append(dict(sample=label,**angles.to_dict()))
    for desc,L in zip(['moving','stationary'],ls):
        k=L.argmax()
        peaks.append(dict(sample=label,model=desc,E=grid[k,0],N=grid[k,1],best=L[k],center=L[mid]))
    if label in ['first','hold','combined']:
        pd.DataFrame(dict(east=grid[:,0],north=grid[:,1],move=ls[0],fixed=ls[1])).to_csv(label+'_map.csv',index=False)
        for kind in ('old','mix','center'):sim(label,kind,g,g[kind+'_delta'].sum())
    days=np.floor(df.mjd).nunique()
    row=dict(sample=label,N=len(df),days=days,old=delta,mixture=g.mix_delta.sum(),center=g.center_delta.sum(),
        profile=ls[0].max()-ls[1].max(),ideal_old=np.sqrt(g.old_sq.sum()),ideal_center=np.sqrt(g.center_sq.sum()),
        best_direction=angles.idxmax()[-3:],nr_better=(angles>angles.turn_000+1e-6).sum(),
        many=df.delta_many.sum(),few=df.delta_few.sum(),mask=df.delta_mask.sum(),above3=((df.flux/df.err)>3).sum(),
        negative=(df.flux<0).sum(),median_chi=df.chi.median(),median_chi_masked=df.chi_masked.median(),
        span_year=g.ep.max()-g.ep.min(),motion_mas=1000*np.linalg.norm(pm)*(g.ep.max()-g.ep.min()))
    rows.append(row)
    if label not in ['first','hold','combined']:return
    x=df.sort_values('mjd').copy()
    x['group']=x.mjd.diff().gt(1).cumsum()
    for group,v in x.groupby('group'):
        times.append(dict(sample=label,group=group,start_mjd=v.mjd.min(),end_mjd=v.mjd.max(),
           start=Time(v.mjd.min(),format='mjd').isot[:10],end=Time(v.mjd.max(),format='mjd').isot[:10],
           count=len(v),score=v.observed_improvement.sum(),omit=delta-v.observed_improvement.sum()))
    for lo,hi in [(1.65,1.99),(1.8,2.4),(2,2.35),(2.4,3.2),(3.2,3.85),(3.85,5.05),(4.2,5.05)]:
        v=df[(df.wave>=lo)&(df.wave<hi)]
        if not len(v):continue
        data={k:v[k].median() for k in 'flux expanded sparse fixed constant smaller altpsf comp err masked no_galaxy'.split()}
        med=v.assign(day=np.floor(v.mjd)).groupby('day').flux.median()
        summaries.append(dict(sample=label,lo=lo,hi=hi,n=len(v),days=len(med),daymedian=med.median(),wave=v.wave.median(),**data))
for label,sel in [('first',isfirst),('hold',keep),('combined',np.ones(len(d),bool))]:
    summary(label,sel)
    for det in range(3,7):summary(label+'_D%d'%det,sel&(d.detector==det))
    for which in [True,False]:summary(label+('_early' if which else '_late'),sel&((d.mjd<60950)==which))
    for which in [True,False]:summary(label+('_red' if which else '_blue'),sel&((d.wave>=3.2)==which))
for cutoff in [1,2.4,12,24,48]:
    summary('hold_gap_%gh'%cutoff,keep&(d.hours_from_first>cutoff))
for file,values in [('scores',rows),('directions',dirs),('fits',peaks),('visits',times),('simulations',sims),('color',summaries)]:
    out=pd.DataFrame(values);out.to_csv(file+'.csv',index=False)
    if file in ['scores','simulations','visits']:print(file,'\n',out.round(4).to_string(index=False))

