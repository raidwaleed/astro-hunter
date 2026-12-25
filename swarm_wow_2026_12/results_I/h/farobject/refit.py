from fit import *
import json
from scipy.ndimage import map_coordinates
z=np.load('stk_45.npz');tm=z['tm'];SN=z['SN'].astype('f4');W=z['W'];wt=z['wt'];night=z['night'];c0,PX,ra1,d0=[float(z[k]) for k in('c0','PX','ra1','d0')]
rows=load('2026 DE92');f=fit(rows);X=cl(f,300,infl=False);O,tt=obspos(tm,'W84');P=np.array([np.array(predict(x,f['ep'],O,tt)) for x in X])
s0=(P[:,0,0]-P[0,0,0])*c0*3600
def path(s,c):
    kx=np.array([np.polyfit(s0,((P[:,0,j]-P[:,0,0])-(P[0,0,j]-P[0,0,0]))*c0*3600,1)[0] for j in range(len(tm))]);ky=np.array([np.polyfit(s0,(P[:,1,j]-P[0,1,j])*3600,1)[0] for j in range(len(tm))])
    return P[0,0]+(s+kx*s)/3600/c0,P[0,1]+(ky*s+c)/3600
ra,de=path(-438.8,2.0);pts=[];g=np.arange(-1.6,1.61,.1);Gx,Gy=np.meshgrid(g,g)
for n in np.unique(night):
    J=np.where(night==n)[0];m=np.zeros(Gx.shape);w=0
    for j in J:
        x=(ra1-ra[j]-Gx/3600/c0)*c0/PX;y=(de[j]+Gy/3600-d0)/PX
        m+=np.minimum(map_coordinates(SN[j],[y,x],order=1),9)*wt[j];w+=wt[j]**2
    m/=np.sqrt(w);k=m>.6*m.max();dx=(m*Gx*k).sum()/(m*k).sum();dy=(m*Gy*k).sum()/(m*k).sum()
    j=J[len(J)//2-1];sg=2.2/m.max()*.6+.08;pts.append((tm[j],ra[j]+dx/3600/c0,de[j]+dy/3600,sg,sg,'W84'));print(Time(tm[j],format='jd').iso,'S/N %.1f'%m.max(),pts[-1][1:4],'offs %.2f %.2f'%(dx,dy))
json.dump(pts,open('de92_2014.json','w'))
r2=rows+[tuple(p) for p in pts];F=fit(r2);print('chi2 before %.1f/%d after %.1f/%d'%(f['chi2'],f['dof'],F['chi2'],F['dof']),'2014 res sig',F['res'][len(rows):len(r2)].round(2),F['res'][len(r2)+len(rows):].round(2))
Y=cl(F,2000,infl=False);A=np.array(rv2el(Y[:,:3].T,Y[:,3:].T));print('a e q i om w r:');print(A[:,0].round(4));print(A[:,1:].std(1).round(4))
np.savez('de92_fit.npz',s=F['s'],C=F['C'],ep=F['ep'])
for d,c in (('2014-02-18T02:26','W84'),('2014-02-18T02:36','W84'),('2016-04-05T08:15:27','W84'),('2018-05-06T02:51','W84'),('2018-05-07T02:58:16','W84'),('2018-05-13T00:00','W84'),('2013-03-16T03:33','W84'),('2017-07-01T00:01','W84'),('2015-02-27T06:39','W84')):
    O,t_=obspos(np.array([Time(d).jd]),c);Q=np.array([[v[0] for v in predict(x,F['ep'],O,t_)] for x in Y[:300]]);print(d,Q[0].round(5),'sig"',(Q[1:,0].std()*3600).round(2),(Q[1:,1].std()*3600).round(2))
