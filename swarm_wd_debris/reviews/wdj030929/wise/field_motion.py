"""Side-by-side motion tests in the white dwarf field. Requires original study files."""
from align import *
from fit import Fit
from scipy.optimize import minimize
from collections import Counter
base=Path("follow")
def extract():
    d=fits.getdata('raw/brick.fits',1)
    keep=np.hypot((d['ra']-vals[0,0])*3600*.357,(d['dec']-vals[0,1])*3600)<260
    keys='objid type ra dec ref_id pmra pmdec parallax flux_w1 flux_w2 shape_r gaia_phot_g_mean_mag'.split()
    with open(base/'sources.csv','w') as h:
        w=csv.writer(h);w.writerow(keys)
        for t in d[keep]:w.writerow([t[k] for k in keys])
if not (base/'sources.csv').exists():extract()
d=np.genfromtxt(base/'sources.csv',delimiter=',',names=True,dtype=None,encoding='utf8')
ra,de=d['ra'],d['dec']
x=(ra-vals[0,0])*3600*np.cos(np.deg2rad(vals[0,1]));y=(de-vals[0,1])*3600
f1,f2=d['flux_w1'],d['flux_w2']
pm=np.hypot(d['pmra'],d['pmdec'])
dist=np.hypot(x,y)
t=np.where(d['objid']==3536)[0][0]
def nb(j):
    r=np.hypot(x-x[j],y-y[j])
    return np.where((r>.1)&((r<12.5)|((r<15)&(d['ref_id']>0))))[0]
cand=(dist>30)&(dist<222)&(y>-178)&(f1>8)&(f1<46)&(f2>6)&(f2<54)
star=np.where(cand&(d['type']=='PSF')&(d['ref_id']>0)&(pm>4)&(d['gaia_phot_g_mean_mag']>16.2))[0]
gal=np.where(cand&(d['type']!='PSF')&(d['ref_id']==0)&(d['shape_r']<1.5))[0]
key=lambda i:np.hypot(np.log(f1[i]/f1[t]),np.log(f2[i]/f2[t]))+.1*abs(len(nb(i))-6)
test=[t,*sorted(star,key=key),*sorted(gal,key=key)[:24]]
def stamps():
    import align
    align.vals=np.stack([ra,de,d['pmra'],d['pmdec'],d['parallax']],axis=1)
    out={j:[] for j in test}
    for row in csv.DictReader(open('selection.csv')):
        if row['status']!='used':continue
        a=np.load(Path('cache')/(Path(row['path']).stem+'.npz'))
        dat,h=fits.getdata(row['path'],header=True)
        w=WCS(h)
        r,c,yr,_,_=align.gaia(h['MJD_OBS'])
        east=(r-ra)*3600*np.cos(np.deg2rad(de));north=(c-de)*3600
        for j in test:
            if j!=t and d['ref_id'][j]==0:east[j],north[j]=east[t],north[t]
        pos=np.column_stack(w.world_to_pixel_values(ra+east/(3600*np.cos(np.deg2rad(de))),de+north/3600))
        dx,dy=a['shift'];sig=float(a['sig'])
        for j in test:
            u,v=pos[j]
            stampj=stamp(dat,u+dx,v+dy,6)
            if stampj is None:continue
            X,Y,z=stampj;z=z-np.nanmedian(z)
            mask=np.isfinite(z)&(abs(z)<9*sig)&(X*X+Y*Y<5.6**2)
            if mask.sum()<72 or mask[X*X+Y*Y<3].sum()<6:continue
            mat=(np.column_stack(w.world_to_pixel_values(ra[j]+(east[j]+np.array([1,0]))/(3600*np.cos(np.deg2rad(de[j]))),de[j]+(north[j]+np.array([0,1]))/3600))-pos[j]).T
            neighbors=nb(j)
            # Use real catalogue motions for neighbours, never the artificial test track.
            pix=np.column_stack(w.world_to_pixel_values(r[neighbors],c[neighbors]))-pos[j]
            out[j].append(dict(name=row['path'],ep=row['season'],band=int(row['band']),x=X,y=Y,z=np.where(mask,z,0.),mask=mask,mat=mat,width=float(a['width']),zp=float(a['zp']),sig=sig,e=east[j],n=north[j],others=pix))
    return out
def model(dd,b,kls=Fit):
    sel=[z for z in dd if z['band']==b]
    g=kls({k:np.array([s[k] for s in sel]) for k in sel[0]},neighbor=False)
    cols=[g.Q]
    for pix in g.d['others'].transpose(1,0,2):
        cols.append((g.psf(pix)*g.weight)[:,:,None])
    g.Q=np.linalg.qr(np.concatenate(cols,axis=2),mode='reduced')[0]
    g.obs=g.project(g.d['z'])
    g.f=1/json.load(open('dr10.json'))['ratio'][b-1]
    return g
def compare(gs):
    eps=sorted(set.union(*(set(g.ep) for g in gs)))
    assert all(list(g.ep)==eps for g in gs)
    def run(md):
        origins=[g.plane([0.,0.]) for g in gs]
        def sc(p):
            return sum(g.profile(g.plane(p) if md=='move' else (1-g.f)*g.plane(p-g.vel)+g.f*origin)[0] for g,origin in zip(gs,origins))
        def opt(mask,start):
            return minimize(lambda p:-mask@sc(p),start,method='L-BFGS-B',bounds=[(-3.5,3.5)]*2,options=dict(ftol=1.e-10)).x
        mask=np.ones(len(eps));p=opt(mask,[0.,0.])
        cv=[]
        for i in range(len(eps)):
            m=mask.copy();m[i]=0
            cv.append(sc(opt(m,[0.,0.]))[i])
        return np.array(cv),p
    a,p=run('move');b,_=run('bg')
    centered=sum(g.profile(g.plane([0.,0.]))[0] for g in gs)
    return dict(gain=(a-b).sum(),wins=(a>b).sum(),centered=(centered-b).sum(),east=p[0],north=p[1])
def process_one(args):
    j,dd=args
    g=[model(dd,b) for b in (1,2)]
    assert all(k.n==10 for k in g)
    return dict(objid=d['objid'][j],sample='target' if j==t else ('star' if d['ref_id'][j]>0 else 'extended'),pm=pm[j],flux1=f1[j],flux2=f2[j],neighbors=len(nb(j)),n=len(dd),**compare(g))
if __name__=='__main__':
    from multiprocessing import Pool
    print('stars',len(star),'galaxies',len(test)-len(star)-1,flush=True)
    samples=stamps()
    with Pool(3) as pool,open(base/'motion.csv','w') as h:
        for i,r in enumerate(pool.imap(process_one,samples.items())):
            if not i:w=csv.DictWriter(h,fieldnames=r.keys());w.writeheader()
            w.writerow(r);h.flush()
            print(r['objid'],r['sample'],r['n'],round(r['gain'],2),r['wins'],flush=True)

