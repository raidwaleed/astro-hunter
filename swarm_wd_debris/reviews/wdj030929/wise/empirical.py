"""Estimate a detector-frame residual profile from local Gaia calibration stars."""
import align
from field_motion import *
from scipy.ndimage import gaussian_filter, map_coordinates, spline_filter
def learn():
    accum={b:[] for b in (1,2)}
    for row in csv.DictReader(open('selection.csv')):
        if row['status']!='used':continue
        a=np.load(Path('cache')/(Path(row['path']).stem+'.npz'))
        dat,h=fits.getdata(row['path'],header=True)
        w=WCS(h)
        r,c,*_=align.gaia(h['MJD_OBS'])
        pos=np.column_stack(w.world_to_pixel_values(r,c))
        for idx,dx,dy,width,snr in a['refs']:
            if snr<18:continue
            u,v=pos[int(idx)]+[dx,dy]
            st=stamp(dat,u,v,5)
            if st is None:continue
            X,Y,z=st; ok=np.isfinite(z)&(X**2+Y**2<21)
            X,Y,z=X[ok],Y[ok],z[ok]
            design=np.array([(1+(X*X+Y*Y)/width**2)**-3,np.ones_like(X),X,Y]).T
            b=np.linalg.lstsq(design,z,rcond=None)[0]
            if b[0]<=0:continue
            rr=(z-design@b)/b[0]
            if np.median(abs(rr))>.08:continue
            accum[int(row['band'])].append(np.array([2*X/width,2*Y/width,rr]).T)
    out={}
    for b,s in accum.items():
        X,Y,u=np.concatenate(s).T
        # grid spacing 0.20 pixel at width 2, Gaussian smoothing 0.20 pixel
        grid=np.arange(-4,4.01,.2)
        ix=np.rint(X*5+20).astype(int);iy=np.rint(Y*5+20).astype(int)
        z=np.zeros((41,41));k=z.copy()
        for i in range(41):
            for j in range(41):
                r=u[(ix==i)&(iy==j)]
                if len(r)>=3:z[i,j]=np.median(r);k[i,j]=1
        z=gaussian_filter(z,1)/np.maximum(gaussian_filter(k,1),.1)
        z*=np.clip(4-np.hypot(grid[None,:],grid[:,None]),0,1)
        out[b]=spline_filter(z)
        print('band, stamps, range',b,len(s),z.min(),z.max(),flush=True)
    return out
class Empirical(Fit):
    def psf(self,r):
        z=super().psf(r)
        x=10*(self.x-r[:,0,None])/self.w+20
        y=10*(self.y-r[:,1,None])/self.w+20
        dz=map_coordinates(profiles[self.d['band'][0]],[x,y],order=3,prefilter=False)
        return np.maximum(0.,z+2/(np.pi*self.w**2)*dz)
if __name__=='__main__':
    profiles=learn()
    import field_motion as fm
    fm.test=[t]
    dd=stamps()[t]
    g=[model(dd,b,Empirical) for b in (1,2)]
    res=[dict(fit=k,**compare(gs)) for k,gs in [('joint',g),('W1',[g[0]]),('W2',[g[1]])]]
    print(res)
    with open('follow/empirical.csv','w') as h:
        w=csv.DictWriter(h,fieldnames=list(res[0]));w.writeheader();w.writerows(res)

