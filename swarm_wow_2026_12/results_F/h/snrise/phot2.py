import sys,io,zipfile,os,requests,numpy as np,pandas as pd,warnings;warnings.filterwarnings('ignore')
from astropy.io import fits
from astropy.wcs import WCS
N=21
def fetch(name,ra,dec,s,cam,ccd):
    out=f'cubes/{name}_s{s}.npz'
    if os.path.exists(out): return out
    u=f'https://mast.stsci.edu/tesscut/api/v0.1/astrocut?ra={ra}&dec={dec}&x={N}&y={N}&units=px&sector={s}'
    for k in range(3):
        try:
            r=requests.get(u,timeout=300);r.raise_for_status();z=zipfile.ZipFile(io.BytesIO(r.content));break
        except Exception as e: err=e
    else: raise err
    h=fits.open(io.BytesIO(z.read(z.namelist()[0])),memmap=False)
    d=h[1].data;t=d['TIME'];f=d['FLUX'];q=d['QUALITY'];w=WCS(h[2].header);x,y=w.all_world2pix(ra,dec,0)
    ok=(q&0b1000000010111111)==0  # keep scattered-light flags separate
    ok&=np.isfinite(t)&(np.nansum(f,axis=(1,2))!=0)
    t=t[ok];f=f[ok];bins=np.floor(t*48).astype(int);ub=np.unique(bins)
    T=np.array([t[bins==b].mean() for b in ub]);F=np.array([np.nanmedian(f[bins==b],axis=0) for b in ub],dtype='f4')
    np.savez_compressed(out,t=T,f=F,x=x,y=y,n=np.array([(bins==b).sum() for b in ub]));return out
def lcs(path,ref=None):
    z=np.load(path);t=z['t'];f=z['f'].astype(float);x=float(z['x']);y=float(z['y'])
    med=np.nanmedian(f,axis=0);yy,xx=np.mgrid[:f.shape[1],:f.shape[2]]
    faint=med<np.nanpercentile(med,60)
    def ap(cx,cy):
        ix,iy=int(round(cx)),int(round(cy))
        a=(abs(xx-ix)<=1)&(abs(yy-iy)<=1);R=np.hypot(xx-cx,yy-cy)
        an=(R>3.5)&(R<8.5)&faint&(np.hypot(xx-x,yy-y)>3.5)
        # plane background on annulus of the difference images
        d=f-np.nanmedian(f[:96],axis=0)
        A=np.c_[np.ones(an.sum()),xx[an]-ix,yy[an]-iy]
        c,*_=np.linalg.lstsq(A,np.nan_to_num(d[:,an]).T,rcond=None)
        return d[:,a].sum(1)-9*c[0]
    tgt=ap(x,y);comps=[];pos=[]
    for cx in range(2,19,4):
        for cy in range(2,19,4):
            if np.hypot(cx-x,cy-y)>4.9: comps.append(ap(cx,cy));pos.append((cx,cy,med[cy-1:cy+2,cx-1:cx+2].mean()))
    return t,tgt,np.array(comps),pos,med,(x,y)
if __name__=='__main__':
    os.makedirs('cubes',exist_ok=True);h=pd.read_pickle('hits2.pkl')
    h=h[h.src.isin(['BTS','Roch'])];part=int(sys.argv[1])
    jobs=[(r.name_,r.ra,r.dec,*x) for r in h.rename(columns={'name':'name_'}).itertuples() for x in r.hit if x[0]>=int(sys.argv[2])]
    for j in jobs[part::2]:
        try: fetch(*j);print('ok',j,flush=True)
        except Exception as e: print('FAIL',j,str(e)[:100],flush=True)
