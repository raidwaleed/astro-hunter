import numpy as np,glob,io,pandas as pd,warnings;warnings.filterwarnings('ignore')
from astropy.io import fits;from astropy.wcs import WCS;from scipy.ndimage import gaussian_filter,maximum_filter,median_filter
from scipy.spatial import cKDTree
R=pd.read_csv('dl/ls_cfht.csv');c=np.cos(np.radians(2.));P=np.load('de92_cfht_clones.npy')
print('sources',1);k=np.polyfit(P[1:,0]-P[0,0],P[1:,1],2)
Rt=cKDTree(np.c_[R.ra*c,R.dec]);L=[]
for f in sorted(glob.glob('dl/cfht/*.fits')):
    o=[]
    for h in fits.open(f)[1:]:
        if h.data is None or min(h.data.shape)<100: continue
        w=WCS(h.header);im=h.data.astype('f4');im-=np.nanmedian(im);b=~np.isfinite(im);im[b]=0
        im-=gaussian_filter(im,40)
        g=gaussian_filter(im,1.7);n=1.4826*np.median(abs(g-np.median(g)));y,x=np.where((g==maximum_filter(g,7))&(g>4*n))
        y0,x0=y,x;dx=(g[y,np.minimum(x+1,g.shape[1]-1)]-g[y,x-1])/(2*(2*g[y,x]-g[y,x-1]-g[y,np.minimum(x+1,g.shape[1]-1)])+1e-9);dy=(g[np.minimum(y+1,g.shape[0]-1),x]-g[y-1,x])/(2*(2*g[y,x]-g[y-1,x]-g[np.minimum(y+1,g.shape[0]-1),x])+1e-9)
        ra,de=w.all_pix2world(x+dx,y+dy,0);o.append(np.c_[ra,de,g[y,x]/n,g[y,x]*4*np.pi*1.7**2])
    o=np.vstack(o);d,i=Rt.query(np.c_[o[:,0]*c,o[:,1]]);m=(d*3600<1.5)&(R.mag_r.values[i]<20)
    for a,q in((0,'ra'),(1,'dec')): o[:,a]-=np.median(o[m,a]-R[q].values[i][m])
    d,i=Rt.query(np.c_[o[:,0]*c,o[:,1]]);m=(d*3600<1)&(R.mag_r.values[i]<21)&(R.mag_r.values[i]>18);zp=np.median(R.mag_r.values[i][m]+2.5*np.log10(o[m,3]))
    mag=zp-2.5*np.log10(o[:,3]);print(f,len(o),'zp',zp.round(2),'mag5',np.median(mag[(o[:,2]>4.6)&(o[:,2]<5.4)]).round(2));L.append(np.c_[o[:,:3],mag])
t=[cKDTree(np.c_[o[:,0]*c,o[:,1]]) for o in L];n=0
def strip(ra,de): return abs(de-np.polyval(k,ra-P[0,0]))*3600
for off,name in((0,'ON'),)+tuple((o_,'off%+d'%o_) for o_ in(-60,-45,45,60)):
    res=[]
    for r in L[0]:
        if strip(r[0],r[1]-off/3600)>22 or not(163.09<r[0]<163.455): continue
        q=[t[j].query([r[0]*c,r[1]]) for j in(1,2)]
        if sorted(x[0] for x in q)[0]*3600>1.: continue
        s=np.sqrt(r[2]**2+L[1][q[0][1],2]**2+L[2][q[1][1],2]**2);dd=Rt.query([r[0]*c,r[1]])[0]*3600
        if dd>1.5 and s<40 and 1: res.append((r[0].round(5),r[1].round(5),round(s,1),round(np.mean([r[3],L[1][q[0][1],3],L[2][q[1][1],3]]),2),round(dd,1),round(strip(r[0],r[1]-off/3600),1),round((r[0]-P[0,0])*3600,1)))
    print(name,len(res));
    if 1: [print(x) for x in sorted(res,key=lambda x:-x[2])]

hit=np.mean([min(tt_.query([p[0]*c,p[1]])[0]*3600 for tt_ in t)<25 and not(163.18<p[0]<163.20) for p in P[1:]]);near=np.mean([Rt.query([p[0]*c,p[1]])[0]*3600<1.5 for p in P[1:]])
print('clone frac on data',hit,'within 1.5in of catalogue source',near)
