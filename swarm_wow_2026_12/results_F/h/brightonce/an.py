import numpy as np,pandas as pd,sys
d=pd.concat([pd.read_parquet(f) for f in sys.argv[1].split(',')]).drop_duplicates(['source_id','transit_id'])
c=pd.read_csv('cand1.csv').set_index('source_id')
def ev(t,m,sg):
    """sg=+1 dip. one contiguous run holding all excursions"""
    x=sg*(m-np.median(m)); s=1.4826*np.median(np.abs(x-np.median(x))); amp=np.sort(x)[-2]  # 2nd largest: robust
    if amp<0.03: return None
    thr=max(4*s,0.25*amp); h=x>thr; low=x<-thr
    i=np.where(h)[0]
    if len(i)<3: return None
    a,b=i[0],i[-1]; dur=t[b]-t[a]
    fill=h[a:b+1].mean()
    # drop up to one outlying transit
    visits=1+np.sum(np.diff(t[i])>1.5)
    base=~h
    return dict(amp=amp,s=s,nh=len(i),visits=visits,t0=t[a],t1=t[b],dur=dur,fill=fill,nb=a,na=len(t)-1-b,nlow=low.sum(),gapb=t[a]-t[a-1] if a else np.nan,gapa=t[b+1]-t[b] if b<len(t)-1 else np.nan,tpk=t[np.argmax(x)])
R=[]
for sid,g in d.groupby('source_id'):
    g=g.sort_values('g_obs_time'); g=g[np.isfinite(g.g_mag)&(g.g_n_obs>=4)]
    if len(g)<15: continue
    t,m=g.g_obs_time.values,g.g_mag.values
    for sg,nm in ((1,'dip'),(-1,'up')):
        e=ev(t,m,sg)
        if not e: continue
        e['ndone']=len(m)
        w=(t>=e['t0'])&(t<=e['t1'])&(sg*(m-np.median(m))>max(4*e['s'],.25*e['amp']))
        for b in('bp','rp'):
            y=g[b+'_mag'].values; e['a'+b]=sg*(np.nanmedian(y[w])-np.nanmedian(y[~w])); 
        e['ag']=sg*(np.median(m[w])-np.median(m[~w]))
        e.update(source_id=sid,ev=nm,side=c.side.get(sid),G=np.median(m)); R.append(e)
r=pd.DataFrame(R); r['mjd0']=r.t0+55197; r['mjd1']=r.t1+55197
r.to_csv(sys.argv[2],index=False)
lone=r[(r.visits>=2)&(r.dur>=2)&(r.dur<700)&(r.fill>=.8)&(r.nlow<=1)&(r.nb>=3)&(r.na>=3)&(r.abp>0.5*r.ag)&(r.arp>0.3*r.ag)]
print('stars',d.source_id.nunique(),'events',len(r),'lone',len(lone)); print(lone.groupby('ev').size())
lone.sort_values('amp',ascending=False).to_csv('lone.csv',index=False)
