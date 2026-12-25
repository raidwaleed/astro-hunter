import pandas as pd,numpy as np,requests,io,sys,time
from concurrent.futures import ThreadPoolExecutor
fn,out=sys.argv[1:3]
d=pd.read_csv(fn).drop_duplicates('oid')
def zn(o):
    r=int(o)-2**55;y,r=divmod(r,26**7);s=''
    for _ in range(7): r,m=divmod(r,26);s=chr(97+m)+s
    return f'ZTF{y:02d}{s}'
d['zoid']=[zn(o) if s==0 else '' for o,s in zip(d.oid,d.sid)]
d.to_csv(fn,index=False)
def T(q):
    for _ in range(4):
        try:
            r=requests.post('https://tap.alerce.online/tap/sync',data=dict(REQUEST='doQuery',LANG='ADQL',FORMAT='csv',QUERY=q,MAXREC='300000'),timeout=100)
            if r.ok and r.text[:3] in('oid','OID'): return pd.read_csv(io.StringIO(r.text))
            e=r.text[:200]
        except Exception as x:e=str(x)
        time.sleep(2)
    print('FAIL',e);return pd.DataFrame()
z=d[(d.sid==0)&(d.n_det>=3)&(d.n_det<1500)].zoid.tolist();L=d[(d.sid==1)&(d.n_det>=3)].oid.tolist()
A=[T(f"select oid,mjd,fid,isdiffpos,magpsf,sigmapsf,magpsf_corr,distnr,drb,ra,dec from ztf.detection where oid in ("+','.join(f"'{x}'" for x in z[i:i+40])+")") for i in range(0,len(z),40)]
pd.concat(A).drop_duplicates(['oid','mjd','fid']).to_csv(out+'_ztf.csv',index=False)
A=[T("select d.oid,d.measurement_id,d.mjd,d.band,d.ra,d.dec,x.psfflux,x.psffluxerr,x.scienceflux,x.snr,x.isnegative,x.extendedness,x.reliability from alerce_tap.detection d join alerce_tap.lsst_detection x on d.oid=x.oid and d.measurement_id=x.measurement_id where d.oid in ("+','.join(map(str,L[i:i+40]))+")") for i in range(0,len(L),40)]
pd.concat(A).to_csv(out+'_lsst.csv',index=False)
print(len(z),len(L))
