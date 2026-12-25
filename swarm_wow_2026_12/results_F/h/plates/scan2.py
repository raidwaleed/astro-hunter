import sys;sys.path.insert(0,'.')
from dasch import *
from concurrent.futures import ThreadPoolExecutor
K=['date_jd','series','plate_number','solution_number','limiting_mag_local','ra_deg','dec_deg','ellipticity','fwhm_deg','plate_center_dist_deg','magcal_magdep','magcal_local_rms','magcal_local_error','magcor_local','aflags','bflags','reject_flag','time_accuracy_days','drad_rms2','exposure_number','npoints_local','ra_cat_corrected','dec_cat_corrected']
def get1(r):
    p=f"lc/{r['id']}.csv"
    d=frame(call('lightcurve',dict(refcat='apass',gsc_bin_index=int(r['gb']),ref_number=int(r['rn']))))
    n=len(d)
    if n: d=d[d.magcal_magdep.notna()][K]
    d.to_csv(p+'.gz',index=False);return n,len(d)
def work(a):
    i,t=a
    out=[]
    try:
        c=cat(t.ra,t.dec,240)
        if not len(c): return [dict(id=f'T{i}',kind='T',status='nocat')]
        c['sep']=np.hypot(c.dra_asec*np.cos(np.radians(t.dec)) if False else c.dra_asec,c.ddec_asec)
        n=c[c.sep<5].sort_values('sep')
        if not len(n): return [dict(id=f'T{i}',kind='T',status='nomatch')]
        s=n.iloc[0]
        rows=[('T',s)]
        q=c[(c.sep>40)&(c.stdmag<90)]
        if len(q) and i%3==0: rows.append(('N',q.iloc[(q.stdmag-min(s.stdmag,17)).abs().argmin()]))
        for k,s in rows:
            r=dict(id=f'{k}{i}',kind=k,gb=int(s.gsc_bin_index),rn=int(s.ref_number),ra=s.ra_deg,dec=s.dec_deg,stdmag=s.stdmag,color=s.color,sep=s.sep,name=t['name'],type=t.type,vmag=t.mag,src=t.src)
            r['nall'],r['ndet']=get1(r);r['status']='ok';out.append(r)
    except Exception as e:
        out.append(dict(id=f'X{i}',kind='X',status=repr(e)[:100],name=t['name']))
    return out
T=pd.read_csv('t2.csv',index_col=0);lo,hi=int(sys.argv[1]),int(sys.argv[2])
f=open(f'w2_{lo}.jsonl','a')
with ThreadPoolExecutor(int(sys.argv[3])) as ex:
    for o in ex.map(work,list(T.iterrows())[lo:hi]):
        for r in o: f.write(json.dumps(r,default=float)+'\n')
        f.flush()
