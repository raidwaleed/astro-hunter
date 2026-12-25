import sys,glob,json,os
import numpy as np,pandas as pd
from concurrent.futures import ProcessPoolExecutor
BAD=(1<<6)|(1<<7)|(1<<9)|(1<<11)|(1<<12)|(1<<13)|(1<<15)|(1<<20)|(1<<21)|(1<<22)|(1<<23)|(1<<24)|(1<<25)|(1<<27)|(1<<28)
FINE=set('a b mf i mc ma ir md bm rb rh rl br s j l h x c bi bo e d mb pc ma rx'.split())
def good(d):
    d=d[d.series.isin(FINE)]
    d=d[(d.aflags.astype('int64')&BAD)==0]
    d=d[(d.magcal_local_rms<0.6)&(d.time_accuracy_days<3)&(d.magcor_local.abs()<1.5)]
    off=3600*np.hypot((d.ra_deg-d.ra_cat_corrected)*np.cos(np.radians(d.dec_deg)),d.dec_deg-d.dec_cat_corrected)
    d=d.assign(off=off)
    return d.sort_values('date_jd')
def one(r):
    p=f"lc/{r['id']}.csv.gz"
    try: d=pd.read_csv(p)
    except Exception: return None
    o=dict(r);o['ngood']=0
    if not len(d): return o
    d=good(d);d=d.assign(pl=d.series.astype(str)+d.plate_number.astype(str)).drop_duplicates('pl')
    n=len(d);o['ngood']=n
    if n<3: return o
    m=d.magcal_magdep.values;t=d.date_jd.values;yr=1900+(t-2415020.5)/365.25;s=d.series.values
    med=np.median(m);o['med']=med;o['rms']=1.4826*np.median(abs(m-med));o['bright']=np.sort(m)[min(2,n-1)]
    base=med if n>=15 else min(max(med,r['stdmag'] if r['stdmag']<90 else 16),17)
    o['base']=base
    o['cdm']=med-r['stdmag'] if r['stdmag']<90 else np.nan;o['cz']=abs(o['cdm'])/max(o['rms'],.12)
    # eruption: >=3 plates in a 200 d window all brighter than base by 1.2
    b=np.where(m<base-1.2)[0];best=(0,)
    for i in b:
        w=b[(t[b]>=t[i])&(t[b]<t[i]+200)]
        k=len(w)
        if k>=3 and len(set(np.round(t[w])))>=2:
            # inside window fraction bright
            al=((t>=t[i])&(t<=t[w[-1]])).sum()
            sc=k*(base-np.median(m[w]))*k/al
            if sc>best[0]: best=(sc,k,al,len(set(s[w])),yr[i],yr[w[-1]],base-np.median(m[w]),np.min(m[w]),np.median(d.off.values[w]))
    if best[0]>0:
        for a,v in zip(['e_sc','e_k','e_all','e_ser','e_y0','e_y1','e_amp','e_min','e_off'],best): o[a]=v
        o['e_nother']=int(sum(m<base-1.2)-best[1])
    # long-term: change point with min 8 per side using medians, comparing same series groups
    if n>=16:
        bs=0
        for y in range(1895,1988,3):
            A=yr<y;B=~A
            if A.sum()>=8 and B.sum()>=8 and len(set(s[A]))>=1:
                dm=np.median(m[B])-np.median(m[A]);sg=np.hypot(*[1.4826*np.median(abs(x-np.median(x))) for x in (m[A],m[B])])
                z=abs(dm)/max(sg,.12)
                if z*abs(dm)>bs: bs=z*abs(dm);o.update(l_y=y,l_dm=dm,l_z=z,l_nA=int(A.sum()),l_nB=int(B.sum()),l_sc=bs)
    return o
if __name__=='__main__':
    R=[json.loads(l) for f in sys.argv[2:] for l in open(f)]
    ok=[r for r in R if r['status']=='ok']
    with ProcessPoolExecutor(2) as ex: O=[o for o in ex.map(one,ok,chunksize=40) if o]
    d=pd.DataFrame(O);d.to_csv(sys.argv[1],index=False)
    print(pd.Series([r['status'][:40] for r in R]).value_counts());print(d.groupby('kind').agg(n=('id','size'),good15=('ngood',lambda x:(x>=15).sum()),good3=('ngood',lambda x:(x>=3).sum()),er=('e_sc','count')))
