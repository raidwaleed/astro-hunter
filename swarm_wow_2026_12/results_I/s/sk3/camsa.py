import pandas as pd,numpy as np
from scipy.stats import poisson
r=np.radians
d=pd.read_csv('cams/v3.csv',header=None,skiprows=4,low_memory=False)
import csv
rows=list(csv.reader(open('cams/v3.csv')))[:9]; h=rows[2]; print([(i,x) for i,x in enumerate(h) if i>38 and x!='±']); 
ix=lambda n:[i for i,x in enumerate(h) if x==n]
n=lambda i:pd.to_numeric(d[i],errors='coerce')
D=pd.DataFrame({'vg':n(ix('V Geocentric')[0]),'svg':n(ix('V Geocentric')[0]+1),'ra':n(ix('R.A. Geocentric')[0]),'de':n(ix('Decl. Geocentric')[0]),'sde':n(ix('Decl. Geocentric')[0]+1),'sol':n(ix('Solar Longitude')[0]),'pair':d[ix('Pairs Flag')[0]] if ix('Pairs Flag') else '','date':d[ix('Date')[1]]}); print(len(D),D.describe().round(2).to_string(),D.pair.value_counts().head())
D=D[(D.vg>5)&(D.pair.astype(str).str.strip()!='1')]
eps=r(23.4393);a,b=r(D.ra),r(D.de)
D['bet']=np.degrees(np.arcsin(np.sin(b)*np.cos(eps)-np.cos(b)*np.sin(eps)*np.sin(a)));D['scl']=(np.degrees(np.arctan2(np.sin(a)*np.cos(eps)+np.tan(b)*np.sin(eps),np.cos(a)))-D.sol)%360
def sep(a,b,c,e): return np.degrees(np.arccos(np.clip(np.sin(r(b))*np.sin(r(e))+np.cos(r(b))*np.cos(r(e))*np.cos(r(a-c)),-1,1)))
L={'D':(132.8,245.9,-38.5,56.2),'A':(338.9,239.2,63.9,42.5),'B':(198.1,287.0,51.8,51.5),'C':(178.1,307.9,51.2,47.7),'J':(343.5,253.5,50.5,52.6)}
for k,(s,sl,be,v) in L.items():
    ds=(D.sol-s+180)%360-180
    for R in(2.5,3.5):
        c=(sep(D.scl,D.bet,sl,be)<R)&(abs(D.vg/v-1)<.07);T=(abs(ds)<2).sum()/((abs(ds)>4)&(abs(ds)<20)).sum()
        x=(c&(abs(ds)<2)).sum();m=(c&(abs(ds)>4)&(abs(ds)<20)).sum()*T;print(k,R,x,round(m,2),'p %.1e'%poisson.sf(x-1,max(m,.05)),np.histogram(ds[c],np.arange(-21,22,2))[0],D[c&(abs(ds)<2)].date.astype(str).str[-10:].tolist() if x<16 else '')
