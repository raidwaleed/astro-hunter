import pandas as pd,numpy as np
v=pd.read_pickle('cand_visits2.pkl'); c=pd.read_csv('cj.csv').set_index('sdss_id')
def fit(t,y,s,P):
    ph=2*np.pi*t/P; A=np.c_[np.ones_like(t),np.cos(ph),np.sin(ph)]; x=np.linalg.lstsq(A/s[:,None],y/s,rcond=None)[0]; return (((y-A@x)/s)**2).sum(),x[0],np.hypot(x[1],x[2])
for i in [54780140,96884061,60301787,75049952]:
    q=v[v.sdss_id==i]; t=q.tai_beg.values/86400; y=q.v.values; s=q.s.values; r=c.loc[i]
    Ps=np.exp(np.arange(np.log(max(r.Pmin*.8,.4)),np.log(200),.00005)); R=np.array([fit(t,y,s,P) for P in Ps[::1]]) if len(Ps)<150000 else None
    ok=R[:,0]<R[:,0].min()+4; print(i,'n',len(t),'Pmin',round(r.Pmin,1),'chi2min',R[:,0].min().round(1),'K range within dchi2<4:',R[ok,2].min().round(0),R[ok,2].max().round(0),'n P ok',ok.sum())
    if r.Peb==r.Peb:
        for P in (r.Peb,2*r.Peb): 
            x=fit(t,y,s,P); f=1.036e-7*x[2]**3*P; print('   EB P',round(P,4),'chi2',round(x[0],1),'gam',round(x[1],1),'K',round(x[2],1),'f(M)',round(f,3))
