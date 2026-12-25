import pandas as pd,numpy as np,pickle
from kep import night,basis
from scipy.optimize import least_squares
d=pd.read_csv('ep.bin')
def tup(s,b=False):
    return [x.strip()=='true' if b else (np.nan if x.strip() in('','NaN','null') else float(x)) for x in str(s).strip('()').split(',')]
def load(sid):
    R=[]
    for r in d[d.source_id==sid].itertuples():
        t=np.array(tup(r.obs_time_tcb));x=np.array(tup(r.centroid_pos_al));s=np.array(tup(r.centroid_pos_error_al));a=np.array(tup(r.scan_pos_angle));u=np.array(tup(r.used_by_agis_al,True))
        n=min(map(len,(t,x,s,a,u)));t,x,s,a,u=[q[:n] for q in(t,x,s,a,u)];g=u&np.isfinite(x)&np.isfinite(s)
        if g.sum()<3:continue
        m=np.median(x[g]);k=g&(abs(x-m)<5*max(.1,1.48*np.median(abs(x[g]-m))))
        w=1/(s[k]**2+.03**2);R.append((np.mean(t[k])/86400e9+55197.0-0.0008,np.sum(w*x[k])/w.sum(),np.hypot(1/np.sqrt(w.sum()),0.06),np.radians(np.mean(a[k])),r.parallax_factor_al))
    return np.array(R)
for u,sid,P0 in(('G17536660598405',120581932685904128,129.758),('G16175333281616',3379522027909476352,53.454)):
    A=load(sid);t,x,s,a,pf=A.T;print(u,len(A),'transits',t.min(),t.max())
    T=(t-57936)/365.25;B=np.c_[np.sin(a),np.cos(a),T*np.sin(a),T*np.cos(a),pf];w=1/s
    def fit(M):
        c=np.linalg.lstsq(M*w[:,None],x*w,rcond=None)[0];C=np.linalg.pinv((M*w[:,None]).T@(M*w[:,None]));return c,np.sqrt(np.diag(C)),np.sum(((x-M@c)*w)**2),C
    c,e,c5,_=fit(B);print(' 5p chi2 %.1f dof %d plx %.3f+-%.3f rms %.3f'%(c5,len(x)-5,c[4],e[4],np.std(x-B@c)))
    def orb(P,ec,T0):
        b=basis(t,P,ec,T0);X=b[:,1];return X
    def full(P,ec=0,T0=57936.):
        from kep import E
        z=E(2*np.pi*(t-T0)/P,ec);X=np.cos(z)-ec;Y=np.sqrt(1-ec**2)*np.sin(z);return np.c_[B,X*np.sin(a),Y*np.sin(a),X*np.cos(a),Y*np.cos(a)]
    c,e,cc,C=fit(full(P0));print(' at RV period (circular): chi2 %.1f plx %.3f+-%.3f TI (B,G,A,F)='%(cc,c[4],e[4]),c[5:].round(3),e[5:].round(3))
    Bb,G,Aa,F=c[5:];k=(Aa**2+Bb**2+F**2+G**2)/2;m=Aa*G-Bb*F;a0=np.sqrt(k+np.sqrt(max(k*k-m*m,0)));ci=m/a0**2;print('  a0 %.3f mas cos i %.2f'%(a0,ci))
    per=np.exp(np.linspace(np.log(20),np.log(1200),6000));ch=np.array([fit(full(p))[2] for p in per]);o=np.argsort(ch)[:400]
    pk=[]
    for i in o:
        if all(abs(per[i]/per[j]-1)>.02 for j in pk):pk.append(i)
    print('  best periods',[(round(per[i],1),round(ch[i],1)) for i in pk[:6]],'rank of RV period: frac better',np.mean(ch<cc))
