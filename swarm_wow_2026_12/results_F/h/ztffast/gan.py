import sys,io,zipfile,numpy as np,pandas as pd,json,gzip
from per import prep
def gl(i):
    b=open(f'gep_{i}.zip','rb').read()
    if b[:2]==b'PK':
        z=zipfile.ZipFile(io.BytesIO(b)); return pd.concat([pd.read_csv(io.BytesIO(z.read(n))) for n in z.namelist() if n.endswith('csv')])
    if b[:2]==b'\x1f\x8b': b=gzip.decompress(b)
    return pd.read_csv(io.BytesIO(b))
if __name__=='__main__':
    d=gl(sys.argv[1]); print(d.shape); print(d.dtypes.to_string()); print(d.iloc[0].to_string()[:2500])
