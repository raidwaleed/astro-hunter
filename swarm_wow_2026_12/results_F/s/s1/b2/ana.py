import pandas as pd,numpy as np,glob
e=pd.concat([pd.read_parquet(f) for f in sorted(glob.glob('ep_*.parquet'))]).drop_duplicates(['source_id','transit_id']);F=pd.read_csv('field.csv')
e['mjd']=e.g_obs_time.astype(float)+(55197.0 if e.g_obs_time.max()<20000 else 0)
print('stars',e.source_id.nunique(),'cols',list(e.columns),'flag values',e.transit_proc_flags.value_counts().head(6).to_dict())
ids=[4803275133590057472,5495323759453731328,572050405006039680,268743186114277248,3141120625377122944,3163910134163924480,2627646732401762304,5630828263957402240,3021604948386994560,2177632840950804352]
def norm(g):
    g=g.sort_values('mjd').copy()
    for b in('g','bp','rp'): g['d'+b]=(g[b+'_mag']-g[b+'_mag'].median())*1e3
    return g
C={s:norm(g) for s,g in e.groupby('source_id')}
W={}
for s in ids:
    if s not in C: print(s,'NO EPOCHS');continue
    g=C[s];sg=-1 if s!=2177632840950804352 else 1
    x=(sg*g.dg).values;sm=pd.Series(x).rolling(3,center=True,min_periods=1).median().values
    k=int(np.argmax(sm));lim=.35*sm[k];a=b=k
    while a>0 and sm[a-1]>lim:a-=1
    while b<len(sm)-1 and sm[b+1]>lim:b+=1
    t=g.mjd.values;inn=np.zeros(len(g),bool);inn[a:b+1]=1;W[s]=(t[a],t[b])
    r=lambda c,m:np.nanmedian(g[c].values[m])
    # other excursions
    o=~inn&((t<t[a]-60)|(t>t[b]+250));oth=np.nanpercentile(x[o],98) if o.sum() else np.nan
    fs=[c for c in F[F.t==s].source_id if c in C and c!=s]
    dd=[];same=[]
    for c in fs:
        h=C[c];m=(h.mjd>=t[a]-.5)&(h.mjd<=t[b]+.5)
        if m.sum()>=3 and (~m).sum()>8: dd.append((h.dg[m].median()-h.dg[~m].median(),h.dbp[m].median()-h.dbp[~m].median(),h.drp[m].median()-h.drp[~m].median()))
        for tt in t[inn]:
            j=np.argmin(abs(h.mjd.values-tt))
            if abs(h.mjd.values[j]-tt)<.02: same.append(h.dg.values[j])
    dd=np.array(dd)
    print('\n==',s,'ntr',len(g),'event MJD %.0f-%.0f n=%d'%(t[a],t[b],inn.sum()),'prev/next transit %.0f %.0f'%(t[a-1] if a else np.nan,t[b+1] if b<len(t)-1 else np.nan),'peak(3-med) %.0f'%(-sm[k] if sg<0 else sm[k]))
    print('  in-out dG %.1f dBP %.1f dRP %.1f mmag | quiet scatter G %.1f'%tuple([r(c,inn)-r(c,o) for c in('dg','dbp','drp')]+[1.48*np.nanmedian(abs(x[o]-np.nanmedian(x[o])))]),'98pct elsewhere %.0f'%oth,'flags in/out',set(g.transit_proc_flags[inn]),g.transit_proc_flags[o].value_counts().head(3).to_dict(),'nobs',g.g_n_obs[inn].median())
    if len(dd): print('  field n=%d G med %.1f MAD-sig %.1f max|.| %.1f ; BP med %.1f RP med %.1f ; n beyond target/2: %d | simultaneous transits %d med %.1f sig %.1f'%(len(dd),np.median(dd[:,0]),1.48*np.median(abs(dd[:,0]-np.median(dd[:,0]))),abs(dd[:,0]).max(),np.nanmedian(dd[:,1]),np.nanmedian(dd[:,2]),(abs(dd[:,0])>abs(r('dg',inn)-r('dg',o))/2).sum(),len(same),np.median(same) if same else np.nan,1.48*np.median(np.abs(same)) if same else np.nan))
import pickle;pickle.dump((C,W),open('C.pkl','wb'))
