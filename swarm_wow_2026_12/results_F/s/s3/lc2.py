import pandas as pd,numpy as np
d=pd.read_csv('neo_raw.csv'); P={'P2447040':(196.57399,53.65201),'P2455498':(260.0219,53.9508),'P31715':(159.9288,-0.7079)}
H={'P2447040':'P2447040','P2455498':'V0247','P31715':'V0630'}
for n,(a,b) in P.items():
    s=d[d.id==n].copy(); c=np.cos(np.radians(b)); s['r']=np.hypot((s.ra-a)*c,s.dec-b)*3600; print(n,len(s),'within 3',(s.r<3).sum(),'others 3-8',(s.r>=3).sum())
    s=s[(s.r<3)&(s.qual_frame>0)&(s.qi_fact>0)&(s.saa_sep>0)&(s.w1rchi2<10)].sort_values('mjd'); s['v']=(s.mjd.diff()>60).cumsum()
    o=[]
    for v,g in s.groupby('v'):
        m=lambda x:(np.median(x),1.2533*max(1.48*np.median(abs(x-np.median(x))),.01)/len(x)**.5)
        w1,w2=m(g.w1mpro.dropna()),m(g.w2mpro.dropna()); o.append((g.mjd.mean(),len(g),*w1,*w2,w1[0]-w2[0],((g.ra-a)*c*3600).median(),((g.dec-b)*3600).median()))
    o=pd.DataFrame(o,columns='mjd n w1 e1 w2 e2 c12 dE dN'.split()); print(o.round(3).to_string()); o.to_csv(f'lc_{n}.csv')
    h=pd.read_csv(f'../../h/irtransient/lead_{H[n]}.csv'); print('hunter w1/w2 max bright',h.w1.min(),h.w2.min(),'mine',o.w1.min(),o.w2.min())
