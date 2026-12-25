from t import *
import zipfile,io
for s in (120581932685904128,):
    b=epoch([s],'EPOCH_ASTROMETRY'); open('ea.bin','wb').write(b); print(len(b),b[:4])
    if b[:2]==b'PK':
        z=zipfile.ZipFile(io.BytesIO(b))
        for n in z.namelist(): print(n); d=z.read(n); open('ea.csv','wb').write(d); print(d[:1500])
b=epoch([120581932685904128],'EPOCH_PHOTOMETRY'); open('ep.bin','wb').write(b); print(b[:4])
