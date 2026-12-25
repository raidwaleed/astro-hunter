import time,numpy as np,pyarrow.fs as pf,pyarrow.parquet as pq,astropy.units as u
from astropy_healpix import HEALPix
H=HEALPix(32,order='nested'); 
ra,dec=342.953459,-20.608018
k=int(H.lonlat_to_healpix(ra*u.deg,dec*u.deg)); print(k)
fs=pf.S3FileSystem(anonymous=True,region='us-west-2')
t=time.time()
p=f'nasa-irsa-wise/wise/neowiser/catalogs/p1bs_psd/healpix_k5/year5/neowiser-healpix_k5-year5.parquet/healpix_k0={k>>10}/healpix_k5={k}/part0.snappy.parquet'
f=pq.ParquetFile(fs.open_input_file(p)); m=f.metadata; print(m.num_rows,m.num_row_groups,time.time()-t)
names=[m.schema.column(i).name for i in range(m.num_columns)]
for c in ('ra','dec','spt_ind','htm20','mjd'):
    j=names.index(c); print(c,[(m.row_group(g).column(j).statistics.min,m.row_group(g).column(j).statistics.max) for g in range(min(4,m.num_row_groups))])
