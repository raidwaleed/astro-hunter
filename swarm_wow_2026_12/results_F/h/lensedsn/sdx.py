import pandas as pd,requests,io,sys,time
from concurrent.futures import ThreadPoolExecutor
def sx(d,sh=0):
    d=d[(d.dec>-12)].reset_index(drop=True)
    def q(k):
        b=d.iloc[k:k+80];v=','.join(f"({i},{r:.5f},{e+sh:.5f})" for i,r,e in zip(b.index,b.ra,b.dec))
        for _ in range(3):
            try:
                r=requests.get('https://skyserver.sdss.org/dr17/SkyServerWS/SearchTools/SqlSearch',params=dict(cmd=f"select t.i,s.ra as sra,s.dec as sdec,s.z,s.zwarning,s.class,s.subclass from (values {v}) as t(i,ra,dec) cross apply dbo.fGetNearbySpecObjEq(t.ra,t.dec,0.13) n join SpecObj s on s.specobjid=n.specobjid",format='csv'),timeout=60)
                if r.ok and r.text.startswith('#Table1'):
                    return pd.read_csv(io.StringIO(r.text.split('\n',1)[1])) if len(r.text)>15 and 'i,' in r.text else None
            except Exception as e:pass
            time.sleep(2)
        print('FAIL',k)
    with ThreadPoolExecutor(2) as p:R=[x for x in p.map(q,range(0,len(d),80)) if x is not None and len(x)]
    m=pd.concat(R);return len(d),m.merge(d,left_on='i',right_index=True)
if __name__=='__main__':
    a=pd.read_csv('alerce_sn.csv').rename(columns={'meanra':'ra','meandec':'dec'}).drop_duplicates('oid')
    a=a[(a.deltajd<250)][['oid','ra','dec','ndet','firstmjd','deltajd','class','probability','g_r_max','stellar']].rename(columns={'class':'acls'});print('SN-like objects',len(a))
    for sh,f in ((0,'sdx_real.csv'),(1/60,'sdx_null.csv')):
        n,m=sx(a,sh);m.to_csv(f,index=False);print(f,'searched',n,'matched',m.oid.nunique(),'z>.12',m[m.z>.12].oid.nunique(),flush=True)
