import sys,io,time,struct,threading,requests,json,os
import pandas as pd, pyarrow.parquet as pq
from concurrent.futures import ThreadPoolExecutor
from datafusion import SessionContext, SessionConfig
from datafusion.object_store import Http
B="https://cdn.gea.esac.esa.int/Gaia/gdr4/Photometry/EpochPhotometry/"
reg={}
for l in open('sizes.txt'):
    p,s=l.split(); reg.setdefault(p.split('region=')[1].split('/')[0],[]).append((p[2:],int(s)))
for r in reg: reg[r].sort()
tl=threading.local(); FC={}
class Tail(io.RawIOBase):
    def __init__(s,b,n): s.b=b;s.n=n;s.p=0
    def seekable(s):return True
    def readable(s):return True
    def seek(s,o,w=0): s.p={0:o,1:s.p+o,2:s.n+o}[w];return s.p
    def tell(s):return s.p
    def read(s,n=-1):
        o=s.p-(s.n-len(s.b)); assert o>=0
        n=len(s.b)-o if n<0 else n; s.p+=n; return s.b[o:o+n]
def rng(p,n):
    if p in FC: return FC[p]
    if not hasattr(tl,'s'): tl.s=requests.Session()
    for k in range(6):
        try:
            r=tl.s.get(B+p,headers={'Range':f'bytes={max(0,n-70000)}-{n-1}'},timeout=30)
            if r.status_code==206: break
        except requests.RequestException: pass
        time.sleep(1+k)
    m=pq.read_metadata(Tail(r.content,n))
    st=[m.row_group(i).column(1).statistics for i in range(m.num_row_groups)]
    FC[p]=(min(x.min for x in st),max(x.max for x in st)); return FC[p]
def region(s):
    h=s>>35; base=h>>24
    q=''.join(str((h>>(2*(11-i)))&3) for i in range(12))
    for n in range(1,9):
        k=f"{base:X}"+q[:n]
        if k in reg: return k
def locate(s):
    R=reg.get(region(s))
    if not R: return None
    lo,hi=0,len(R)-1
    while lo<=hi:
        m=(lo+hi)//2; a,b=rng(*R[m])
        if s<a: hi=m-1
        elif s>b: lo=m+1
        else: return R[m][0]
    return None
def main(ids,out):
    t=time.time()
    with ThreadPoolExecutor(16) as ex: loc=dict(zip(ids,ex.map(locate,ids)))
    print('located',sum(v is not None for v in loc.values()),'of',len(ids),'footers',len(FC),time.time()-t,flush=True)
    by={}
    for s,p in loc.items():
        if p: by.setdefault(p,[]).append(s)
    def mk():
        c=SessionContext(SessionConfig().set('datafusion.execution.parquet.pushdown_filters','true').with_target_partitions(1))
        c.register_object_store('https://cdn.gea.esac.esa.int/',Http('https://cdn.gea.esac.esa.int/'),None); return c
    def one(it):
        p,ss=it
        if not hasattr(tl,'c'): tl.c=mk();tl.k=0
        tl.k+=1; n=f't{tl.k}'
        tl.c.register_parquet(n,B+p)
        r=tl.c.sql(f"select source_id,transit_id,g_n_obs,g_obs_time,g_flux,g_flux_error,g_mag,bp_mag,rp_mag,bp_flux_over_error,rp_flux_over_error,transit_proc_flags from {n} where source_id in ({','.join(map(str,ss))})").to_pandas()
        tl.c.deregister_table(n); return r
    todo=dict(by); R=[]
    from concurrent.futures import wait
    for rnd in range(5):
        if not todo: break
        ex=ThreadPoolExecutor(8); fs={ex.submit(one,it):it[0] for it in todo.items()}
        last=time.time(); pend=set(fs)
        while pend and time.time()-last<12:
            dn,pend=wait(pend,timeout=3,return_when='FIRST_COMPLETED')
            for f in dn:
                last=time.time()
                try: R.append(f.result()); todo.pop(fs[f])
                except Exception as e: er=str(e)[:150]
        ex.shutdown(wait=False,cancel_futures=True)
        print('round',rnd,'left',len(todo),round(time.time()-t,1),flush=True)
    d=pd.concat(R); d.to_parquet(out); print('done',d.source_id.nunique(),time.time()-t,flush=True); os._exit(0)
if __name__=='__main__':
    ids=sorted(int(x) for x in open(sys.argv[1]).read().split()); N=600
    for k in range(0,len(ids),N):
        o=sys.argv[2]+f'_{k//N:02d}.parquet'
        if not os.path.exists(o): os.spawnvp(os.P_WAIT,sys.executable,[sys.executable,'-c',f"import fetch;fetch.main({ids[k:k+N]},'{o}')"])
