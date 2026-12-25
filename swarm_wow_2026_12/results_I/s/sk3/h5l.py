import sys;sys.path.insert(0,'pylib');import h5py
f=h5py.File('pansy/pansy_catalogue_v1/level3/pansy_level3_2025-08.h5','r'); L=[]
f.visititems(lambda n,o:L.append((n,getattr(o,'shape',''),str(getattr(o,'dtype',''))[:600])))
print(len(L)); [print(x) for x in L[:70]]; print(dict(f.attrs))
