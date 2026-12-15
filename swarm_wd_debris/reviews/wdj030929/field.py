"""Build a small reproducible subset of the field from the DR10 South Tractor catalog."""
from astropy.io import fits
from astropy.table import Table
import numpy as np,pandas as pd,sys,hashlib
from pathlib import Path
b=fits.getdata(sys.argv[1],1)
dx=(b['ra']-47.37202425865)*np.cos(np.deg2rad(-69.07423262286))*3600
dy=(b['dec']+69.07423262286)*3600
near=np.hypot(dx,dy)<155
keys='objid type ref_id ref_epoch ra dec pmra pmdec flux_w1 flux_w2 fracflux_w1 flux_z shape_r'.split()
a=Table(b[near])[keys].to_pandas()
a['type']=[x.decode().strip() if isinstance(x,bytes) else x.strip() for x in a.type]
a['sep']=np.hypot(dx[near],dy[near])
g={row[0].strip():row for line in Path('inputs/gaia.tsv').read_text().splitlines() if (row:=line.split('\t')) and row[0].strip().isdigit()}
a['ruwe']=[g[str(k)][6].strip() if str(k) in g else '' for k in a.ref_id]
a.sort_values('sep').to_csv('inputs/local.csv',index=False)
print('DR10 SHA256',hashlib.sha256(Path(sys.argv[1]).read_bytes()).hexdigest())
print('retained',len(a))

