from a2 import *
import sys
ix=pd.read_csv('comp_idx.csv');ix=ix[ix.ref!='ERR'];b=pd.read_csv('blue.csv').set_index('source_id')
T=1734533812483812736
ix=pd.concat([ix,pd.DataFrame([dict(source_id=T,ref='apass',file='sdB_apass_420530101041035.csv',std=14.05,color=-.09),dict(source_id=T,ref='atlas',file='sdB_atlas_9712052597.csv',std=14.09,color=-.37)])]).drop_duplicates(['source_id','ref'],keep='last')
R=[]
for r in ix.itertuples():
    try: raw_=pd.read_csv(r.file,low_memory=False)
    except Exception: continue
    if 'magcal_magdep' not in raw_ or not len(raw_): continue
    d,g=prep(raw_)
    g=g[(g.magcal_local_rms<.6)&(g.time_accuracy_days<3)]
    o=dict(id=r.source_id,ref=r.ref,std=r.std,col=r.color,bprp=b.bp_rp.get(r.source_id),G=b.g.get(r.source_id),dec=b.dec.get(r.source_id),n=len(g))
    pre=g[(g.yr<1956)&(g.limiting_mag_local>14.8)]
    o['s'],o['es'],o['ns']=slope(pre)
    for s in('b','mf','rb','rh','a'):
        q=pre[pre.series==s];o['s_'+s],_,o['n_'+s]=slope(q)
    for nm,lo,hi in [('m00',1880,1912),('m30',1925,1940),('m45',1940,1956),('m80',1968,1992)]:
        q=g[(g.yr>lo)&(g.yr<hi)&(g.depth>.5)];o[nm]=q.m.median() if len(q)>=4 else np.nan
    R.append(o)
R=pd.DataFrame(R);R.to_csv('comp.csv',index=False)
for ref in('apass','atlas'):
    q=R[(R.ref==ref)&(R.ns>=25)].copy()
    for k in('m00','m30','m45','m80'): q['d'+k]=q[k]-q['std']
    q['d_e']=q.m45-q.m30; q['d_l']=q.m80-q.m45; q['d_0']=q.m45-q.m00
    t=q[q.id==T].iloc[0];c=q[q.id!=T]
    print('\n',ref,'comps',len(c),'target n',t.ns)
    for k in ['s','s_b','s_mf','s_rb','s_rh','s_a','dm00','dm30','dm45','dm80','d_0','d_e','d_l']:
        x=c[k].dropna()
        if k.startswith('s_'): x=c[k][c['n_'+k[2:]]>=12].dropna()
        if len(x)<3 : print(k,'few',len(x));continue
        print(f"{k:5s} target {t[k]:.4f} comp med {x.median():.4f} mad-sig {1.483*np.median(abs(x-x.median())):.4f} N={len(x)} n>=target {(x>=t[k]).sum()} min {x.min():.3f} max {x.max():.3f}")
    print(q.sort_values('s',ascending=False)[['id','std','col','bprp','G','dec','ns','s','es','dm00','dm30','dm45','dm80']].head(10).round(4).to_string())
