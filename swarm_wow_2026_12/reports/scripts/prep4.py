import re
s=open('../wdp/fast.py').read().replace("open('an.py')","open('../wdp/an.py')"); s=s[:s.index("for lab,g in list")]
s=s.replace("exec(pre)","exec(pre.replace(\"'raw/target.csv'\",\"'../wdp/raw/target.csv'\"))"); exec(s)
import json
# decimated periodogram for the plot: maximum per bin, blind range
B=np.linspace(20,800,2400); ix=np.digitize(f,B); mx=np.maximum.reduceat(P,np.r_[0,np.flatnonzero(np.diff(ix))+1]); cx=np.maximum.reduceat(f,np.r_[0,np.flatnonzero(np.diff(ix))+1])
np.savez('out/p244.npz',f=cx,p=mx); r.assign(o=(d.sort_index().y if False else r.y)).to_csv('out/ztf.csv',index=False); json.dump(dict(f0=float(f0),po=float(po)),open('out/p244.json','w'))
