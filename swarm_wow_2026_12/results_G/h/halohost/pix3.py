import sys;sys.path.insert(0,'/home/user/astro-hunter/swarm_wow_2026_12')
from tools import *
import json,zipfile
from astropy.io import fits
from astropy.wcs import WCS
from scipy.optimize import least_squares
from concurrent.futures import ThreadPoolExecutor
R={}
for l in open('real.jsonl'):
    o=json.loads(l);R[o['tic']]=o
G=pd.read_pickle('g2.pkl').set_index('tic')
Y,X=np.mgrid[:13,:13]
def sec(a):
    ra,de,s=a
    for k in range(3):
        try:
            r=requests.get('https://mast.stsci.edu/tesscut/api/v0.1/astrocut',params=dict(ra=ra,dec=de,x=13,y=13,sector=s),timeout=60);r.raise_for_status();return r.content
        except Exception as e: err=e
    return None
def do(tic):
    o=R[tic];g=G.loc[tic];P,T0,D=o['p'],o['t0'],o['dur']*.8;ra0,de0=g.ra,g.dec;off=[]
    ss=[x[0] for x in o['sectors']][-4:]
    with ThreadPoolExecutor(4) as e: C=list(e.map(sec,[(ra0,de0,s) for s in ss]))
    for s,b in zip(ss,C):
        if b is None: print(tic,s,'FAILED');continue
        try:
            z=zipfile.ZipFile(io.BytesIO(b));h=fits.open(io.BytesIO(z.read(z.namelist()[0])));d=h[1].data;q=d['QUALITY']==0;t=d['TIME'][q];f=d['FLUX'][q].astype(float);ok=np.isfinite(t)&np.isfinite(f).all((1,2));t,f=t[ok],f[ok]
            f-=np.median(np.sort(f.reshape(len(f),-1),1)[:,:35],1)[:,None,None]
            x=(t-T0+P/2)%P-P/2;c=np.round((t-T0)/P);L=[]
            for k in np.unique(c):
                i=(c==k)&(abs(x)<D/2);a=(c==k)&(x>-2*D)&(x<-.8*D);b2=(c==k)&(x<2*D)&(x>.8*D)
                if i.sum()>=2 and a.sum()>=2 and b2.sum()>=2:L.append(.5*(f[a].mean(0)+f[b2].mean(0))-f[i].mean(0))
            L=np.array(L);m=L.mean(0);w=WCS(h[2].header);x0,y0=w.all_world2pix([[ra0,de0]],0)[0]
            e=np.std(m[(abs(X-x0)>3.5)|(abs(Y-y0)>3.5)]);best=None
            for sx in (-2,-1,0,1,2):
                for sy in (-2,-1,0,1,2):
                    q=least_squares(lambda p:((p[0]*np.exp(-((X-p[1])**2+(Y-p[2])**2)/2/.75**2)+p[3]-m)/e).ravel(),[m.max(),x0+sx,y0+sy,0],bounds=([0,x0-4,y0-4,-np.inf],[np.inf,x0+4,y0+4,np.inf]))
                    if best is None or q.cost<best.cost:best=q
            q=best;cov=np.linalg.pinv(q.jac.T@q.jac)
            r1,d1=w.all_pix2world([[q.x[1],q.x[2]]],0)[0];off.append(((r1-ra0)*3600*np.cos(np.radians(de0)),(d1-de0)*3600,21*np.sqrt((cov[1,1]+cov[2,2])/2)))
            print(tic,s,'n',len(L),'offset E %.1f N %.1f +- %.1f'%off[-1],'peak/err %.1f'%(q.x[0]/e),flush=True)
        except Exception as ex: print(tic,s,'FAILED',repr(ex)[:120])
    if off:
        a=np.array(off);wt=1/(a[:,2]**2+2);E,N=(a[:,0]*wt).sum()/wt.sum(),(a[:,1]*wt).sum()/wt.sum();print(tic,'MEAN E %.1f N %.1f +- %.1f'%(E,N,wt.sum()**-.5))
        try:
            n=gaia(f"select source_id,ra,dec,phot_g_mean_mag as g,phot_variable_flag as v from gaiadr3.gaia_source where 1=contains(point(ra,dec),circle({ra0},{de0},0.025)) and phot_g_mean_mag<17.5",budget_s=45)
            n['E']=(n.ra-ra0)*3600*np.cos(np.radians(de0));n['N']=(n.dec-de0)*3600;n['d']=np.hypot(n.E-E,n.N-N);print(n.sort_values('d')[['source_id','g','v','E','N','d']].head(5).round(1).to_string())
        except Exception as ex: print(tic,'neighbours FAILED',repr(ex)[-120:])
for t in map(int,sys.argv[1:]):do(t)
