import time,pyarrow.fs as pf,pyarrow.parquet as pq
from concurrent.futures import ThreadPoolExecutor
fs=pf.S3FileSystem(anonymous=True,region='us-west-2')
C=['ra','dec','mjd','w1mpro','w1sigmpro','w2mpro','w2sigmpro','w1rchi2','qual_frame','saa_sep','moon_masked','cc_flags','qi_fact']
def rd(y,k):
    p=f'nasa-irsa-wise/wise/neowiser/catalogs/p1bs_psd/healpix_k5/year{y}/neowiser-healpix_k5-year{y}.parquet/healpix_k0={k>>10}/healpix_k5={k}/part0.snappy.parquet'
    return pq.ParquetFile(fs.open_input_file(p),pre_buffer=True).read(columns=C)
if __name__=='__main__':
    t=time.time(); a=rd(5,4259); print(a.num_rows,a.nbytes/1e6,time.time()-t)
    t=time.time()
    with ThreadPoolExecutor(6) as ex: r=list(ex.map(lambda y:rd(y,4259).num_rows,range(1,12)))
    print(r,time.time()-t)
