import sys
from fit import *
rows=load('2026 DE92');ra,de=163.33176,2.01333
rows2=rows+[(Time('2016-04-05T08:15:27').jd,ra,de,.15,.15,'CFHT')]
PC['CFHT']=(204.53044,.941705,.337237)
f0=fit(rows);f=fit(rows2);a,e,q,i,om,w,r=rv2el(f['s'][:3,None],f['s'][3:,None]);X=cl(f,300,infl=False);A=rv2el(X[:,:3].T,X[:,3:].T)
print('chi2 without',f0['chi2'],f0['dof'],'with',f['chi2'],f['dof'],'last res sigma',f['res'][len(rows2)-1],f['res'][-1]);print('a',a,A[0].std(),'q',q,A[2].std(),'i',i,'om',om,'w',w)
z=np.load('stk_46.npz');tm=z['tm'];SN=z['SN'].astype('f4');W=z['W'];O,tt=obspos(tm,'W84')
P=np.array([np.array(predict(x,f['ep'],O,tt)) for x in X]);print('2014 pred',P[0,0,0],P[0,1,0],'sig"',P[1:,0,0].std()*3600,P[1:,1,0].std()*3600)
c0,PX=float(z['c0']),float(z['PX']);wt=z['wt'];K=len(tm)
def st(ox,oy):
    ix=np.round((float(z['ra1'])-P[0,0])*c0/PX-ox/.263).astype(int);iy=np.round((P[0,1]-float(z['d0']))/PX+oy/.263).astype(int);v=np.zeros(K);g=np.zeros(K,bool)
    ok=(ix>=0)&(iy>=0)&(ix<SN.shape[2])&(iy<SN.shape[1]);v[ok]=SN[np.arange(K)[ok],iy[ok],ix[ok]];g[ok]=W[np.arange(K)[ok],iy[ok],ix[ok]];return v,g
best=max(((np.minimum(v,5)*wt*g).sum()/np.sqrt((wt**2*g).sum()+1e-9),ox,oy,g.sum()) for ox in np.arange(-25,25.1,.26) for oy in np.arange(-25,25.1,.26) for v,g in [st(ox,oy)] if g.sum()>=6)
print('best within 25"',best);v,g=st(best[1],best[2]);print(v.round(1),g.sum());v,g=st(0,0);print('at pred',v.round(1),g.astype(int))
for d in ('2014-02-18T02:26','2018-05-06T02:51','2018-05-07T02:58:30','2018-05-12T23:59:30','2013-03-16T03:33','2025-02-01','2019-02-06T06:20'):
    O,tt=obspos(np.array([Time(d).jd]),'W84');Q=np.array([[t_[0] for t_ in predict(x,f['ep'],O,tt)] for x in X]);print(d,Q[0].round(5),'sig"',(Q[1:,0].std()*3600).round(2),(Q[1:,1].std()*3600).round(2))
