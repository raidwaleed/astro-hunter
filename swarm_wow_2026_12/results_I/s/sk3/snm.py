import pandas as pd,numpy as np,zipfile,glob
from scipy.stats import poisson
r=np.radians
fs=[]
for f in sorted(glob.glob('snm/*.zip')):
    if '2013A' in f: continue
    z=zipfile.ZipFile(f); d=pd.read_csv(z.open(z.namelist()[0]),usecols=lambda c:c in('_ID1','_sol','_ra_t','_dc_t','_vg','_Y_ut','_Qc','_e','_q','_incl','_peri','_dGP','_dv12%','_stream'),low_memory=False)
    fs.append(d[d._ID1.astype(str).str.contains('UNIFIED')])
d=pd.concat(fs); d=d[d._vg>0]; print(len(d))
eps=r(23.4393); a,b=r(d._ra_t),r(d._dc_t)
d['bet']=np.degrees(np.arcsin(np.sin(b)*np.cos(eps)-np.cos(b)*np.sin(eps)*np.sin(a))); d['scl']=(np.degrees(np.arctan2(np.sin(a)*np.cos(eps)+np.tan(b)*np.sin(eps),np.cos(a)))-d._sol)%360
d.to_parquet('snm.parquet')
def sep(a,b,c,e): return np.degrees(np.arccos(np.clip(np.sin(r(b))*np.sin(r(e))+np.cos(r(b))*np.cos(r(e))*np.cos(r(a-c)),-1,1)))
L={'D':(132.8,245.9,-38.5,56.2),'A':(338.9,239.2,63.9,42.5),'B':(198.1,287.0,51.8,51.5),'C':(178.1,307.9,51.2,47.7),'J':(343.5,253.5,50.5,52.6)}
for k,(s,sl,be,v) in L.items():
    ds=(d._sol-s+180)%360-180; 
    for R in(2.5,3.5):
        c=(sep(d.scl,d.bet,sl,be)<R)&(abs(d._vg/v-1)<.07); T=(abs(ds)<2).sum()/((abs(ds)>4)&(abs(ds)<20)).sum()
        n=(c&(abs(ds)<2)).sum(); m=(c&(abs(ds)>4)&(abs(ds)<20)).sum()*T; print(k,R,n,round(m,2),'p %.1e'%poisson.sf(n-1,max(m,.05)), np.histogram(ds[c],np.arange(-21,22,2))[0], d[c&(abs(ds)<2)]._Y_ut.tolist() if n<15 else '')
