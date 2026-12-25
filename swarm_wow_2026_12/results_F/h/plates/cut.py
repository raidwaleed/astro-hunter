import sys;sys.path.insert(0,'.')
from dasch import *
from score import good
import base64,gzip,matplotlib;matplotlib.use('Agg');import matplotlib.pyplot as plt
from astropy.io import fits
from astropy.wcs import WCS
J=json.loads
idx={}
for f in __import__('glob').glob('*.jsonl'):
    for l in open(f):
        r=J(l);idx[r['id']]=r
fig,ax=plt.subplots(3,4,figsize=(14,10.5))
for a,i in zip(ax,['T10957','T16552','T13006']):
    r=idx[i];d=good(pd.read_csv(f'lc/{i}.csv.gz'));d['yr']=1900+(d.date_jd-2415020.5)/365.25;d.to_csv(f'lead_{i}.csv',index=False)
    b=d[d.series.isin(['a','b','mf','mc','rb'])&(d.limiting_mag_local>15.3)].sort_values('yr')
    n=len(b);pick=b.iloc[[0,1,n-2,n-1]] if n>=4 else b
    for x,(_,p) in zip(a,pick.iterrows()):
        try:
            h=fits.open(io.BytesIO(gzip.decompress(base64.b64decode(call('cutout',dict(plate_id=f'{p.series}{int(p.plate_number):05d}',solution_number=int(p.solution_number),center_ra_deg=r['ra'],center_dec_deg=r['dec']),tries=2)))))
            hd=[q for q in h if q.data is not None][0];w=WCS(hd.header);X,Y=w.all_world2pix(r['ra'],r['dec'],0);s=150
            x0,y0=int(X),int(Y);im=hd.data[max(0,y0-s):y0+s,max(0,x0-s):x0+s]
            lo,hi=np.percentile(im,[2,99.7]);x.imshow(-im if np.median(im)>im.mean()+0 else im,cmap='gray',origin='lower',vmin=None);x.plot(min(x0,s),min(y0,s),'o',mfc='none',mec='r',ms=22)
        except Exception as e: x.text(.1,.5,repr(e)[:60],transform=x.transAxes)
        x.set_title(f"{r['name'][:14]} {p.series}{int(p.plate_number)} {p.yr:.1f} m={p.magcal_magdep:.2f}",fontsize=8);x.axis('off')
plt.tight_layout();plt.savefig('cutouts.png',dpi=75)
