import numpy as np,pandas as pd
d=pd.read_pickle('ast_L1.pkl'); 
for c in('ra','dec','raErr','decErr','snr','midpointMjdTai','psfFlux'): d[c]=pd.to_numeric(d[c])
d['visit']=d.visit.astype(str)
L=pd.read_pickle('d_170587117094174806.pkl'); L['visit']=L.visit.astype(str)
C=np.cos(np.radians(-49.92)); d=d[(d.raErr.notna())&(d.snr.abs()>5)]
# reference per object = median Oct-Dec r,i,z position
late=d[(d.midpointMjdTai>61340)]; g=late.groupby('diaObjectId'); ref=pd.DataFrame({'r0':g.ra.median(),'d0':g.dec.median(),'n':g.size(),'sx':g.ra.std()*C*3600,'sy':g.dec.std()*3600})
ref=ref[(ref.n>=6)&(ref.sx<.3)&(ref.sy<.3)]; print('control objects',len(ref))
d=d.join(ref,on='diaObjectId',how='inner'); d['dx']=(d.ra-d.r0)*C*3600; d['dy']=(d.dec-d.d0)*3600; d=d[d.diaObjectId.astype(str)!='170587117094174806']
def rob(x): return 1.48*np.median(abs(x-np.median(x)))
print('visit band nctrl  med dE  err  med dN  err  scatter | lead dE dN (err) corrected')
LL=L[L.midpointMjdTai>61340]; r0,d0=LL.ra.median(),LL.dec.median(); out=[]
for _,s in L.iterrows():
    c=d[(d.visit==s.visit)]; dx,dy=(s.ra-r0)*C*3600,(s.dec-d0)*3600
    if len(c)<3: print(s.visit,s.band,len(c),'few',round(dx,2),round(dy,2)); continue
    mx,my=c.dx.median(),c.dy.median(); sx,sy=rob(c.dx),rob(c.dy); n=len(c)
    out.append((s.midpointMjdTai,s.band,dx-mx,dy-my,np.hypot(s.raErr*3600,sx/n**.5),np.hypot(s.decErr*3600,sy/n**.5)))
    if s.midpointMjdTai<61240 or n: print(s.visit,s.band,n,f'{mx:.3f} {sx/n**.5:.3f} {my:.3f} {sy/n**.5:.3f} {sx:.3f} | {dx:.3f} {dy:.3f} ({s.raErr*3600:.3f},{s.decErr*3600:.3f}) -> {dx-mx:.3f} {dy-my:.3f}')
o=pd.DataFrame(out,columns='t b x y ex ey'.split()); o.to_csv('L1_corrected.csv')
def wm(v,e,f=0.0): w=1/(e**2+f**2); return (v*w).sum()/w.sum(),w.sum()**-.5
for lab,q in(('July',o[o.t<61240]),('late',o[o.t>61340])):
    a=wm(q.x,q.ex);b=wm(q.y,q.ey); print(lab,len(q),'E %.3f+-%.3f N %.3f+-%.3f'%(a+b),'chi2',(((q.x-a[0])/q.ex)**2).sum().round(1),(((q.y-b[0])/q.ey)**2).sum().round(1))
# empirical: control objects snr<15, mean of same July visits minus late mean
J=['2026062500648','2026070800533','2026071100895']
c=d[d.snr.abs()<15]; e=c[c.visit.isin(J)].groupby('diaObjectId').agg(x=('dx','mean'),y=('dy','mean'),n=('dx','size'))
print('controls snr<15 in the 3 July visits',len(e),'E median',e.x.median(),'robust sd',rob(e.x),'frac |E|>0.2',(e.x.abs()>.2).mean()); print(e[e.n==3].describe())
