import sys;sys.path.insert(0,'.')
from dasch import *
for n,ra,dec in [('T CrB',239.8757,25.9202),('FG Sge',302.9962,20.3349)]:
  for ref in ['apass','atlas']:
    t=time.time();c=cat(ra,dec,15,ref);print(n,ref,time.time()-t);print(c.to_string())
    if len(c):
        c=c.sort_values('stdmag');t=time.time();l=lc(c.gsc_bin_index.iloc[0],c.ref_number.iloc[0],ref);print(time.time()-t,l.shape)
print(list(l.columns));print(l.dropna(subset=['magcal_magdep']).iloc[:3].T.to_string())
