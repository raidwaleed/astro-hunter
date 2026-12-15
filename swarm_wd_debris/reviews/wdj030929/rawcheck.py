"""Optional independent check of the ePSF-row reduction against original full cutouts."""
from pathlib import Path
import hashlib
import numpy as np
import pandas as pd
from native import fit
def check(folder):
    df=pd.read_csv('individual.csv').set_index('frame')
    n=0
    for row in pd.read_csv('retrieved.csv').itertuples():
        fn=folder/Path(row.filename).name
        assert hashlib.sha256(fn.read_bytes()).hexdigest()==row.raw_SHA256
        compare=fit(fn)
        ref=df.loc[fn.name]
        assert ref.status==compare['status']
        for key,v in compare.items():
            if key not in ('frame','status'):
                assert np.isclose(v,ref[key],rtol=2.e-6,atol=1.e-6,equal_nan=True),(fn,key,v,ref[key])
        n+=1
    print('Raw and compact SPHEREx fits agree for all',n,'images.')
if __name__=='__main__':
    import sys
    check(Path(sys.argv[1] if len(sys.argv)>1 else 'native'))
