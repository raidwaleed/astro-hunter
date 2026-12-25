import time, datafusion as df
from datafusion import SessionContext, SessionConfig
from datafusion.object_store import Http
c=SessionConfig().set('datafusion.execution.parquet.pushdown_filters','true').with_target_partitions(1)
ctx=SessionContext(c)
ctx.register_object_store('https://cdn.gea.esac.esa.int/',Http('https://cdn.gea.esac.esa.int/'),None)
u="https://cdn.gea.esac.esa.int/Gaia/gdr4/Photometry/EpochPhotometry/data/region=B000/sector_001/EpochPhotometry_B000_001_001.parquet"
t=time.time(); ctx.register_parquet('a',u); print(time.time()-t)
r=ctx.sql("select min(source_id),max(source_id) from a").to_pandas(); print(r,time.time()-t)
r=ctx.sql("select source_id,count(*) n from a where source_id between 6341200000000000000 and 6341200500000000000 group by source_id").to_pandas(); print(r.head(),time.time()-t)
s=int(r.source_id[0]); t=time.time()
r=ctx.sql(f"select g_obs_time,g_flux,bp_flux,rp_flux from a where source_id={s}").to_pandas(); print(r.head(),len(r),time.time()-t)
