import fetch,time,sys
ids=[int(x) for x in open('ids1.txt').read().split()]; ids=sorted(ids)[:600]
import fetch as F
from datafusion import SessionContext,SessionConfig
from datafusion.object_store import Http
c=SessionContext(SessionConfig().set('datafusion.execution.parquet.pushdown_filters','true').with_target_partitions(1))
c.register_object_store('https://cdn.gea.esac.esa.int/',Http('https://cdn.gea.esac.esa.int/'),None)
for i,s in enumerate(ids[:12]):
    t=time.time(); p=F.locate(s); a=time.time()-t; c.register_parquet(f'q{i}',F.B+p); b=time.time()-t
    n=len(c.sql(f"select g_mag,bp_mag from q{i} where source_id={s}").to_pandas()); print(p[-22:],n,round(a,2),round(b,2),round(time.time()-t,2),flush=True)
