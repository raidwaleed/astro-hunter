# difference image from SPOC 2-min target pixel files: python pix.py TIC P T0 halfdur_h sectors...
import sys,io,numpy as np,pandas as pd,fetch,warnings
from astropy.io import fits
from astropy.wcs import WCS
warnings.filterwarnings('ignore')
tic,P,T0,hd=int(sys.argv[1]),float(sys.argv[2]),float(sys.argv[3]),float(sys.argv[4])/24
q=pd.read_csv('allspoc.csv');q=q[(q.tic==tic)&q.sector.isin([int(x) for x in sys.argv[5:]])]
for f in q.file:
    b=fetch.get(f.replace('_lc.fits','_tp.fits'))
    if b is None: print('no tpf',f);continue
    with fits.open(io.BytesIO(b)) as h:
        d=h[1].data;t=d['TIME'];F=d['FLUX'];ok=np.isfinite(t)&(d['QUALITY']==0);t=t[ok];F=F[ok];ap=h[2].data;w=WCS(h[2].header);ra,de=h[0].header['RA_OBJ'],h[0].header['DEC_OBJ'];pm=(h[0].header['PMRA'],h[0].header['PMDEC'])
    ph=(t-T0+P/2)%P-P/2;i=abs(ph)<hd*.6;o=(abs(ph)>hd*1.6)&(abs(ph)<hd*1.6+.25)
    ep=np.round((t-T0)/P);D=[];Fi=[]
    for e in np.unique(ep[i]):
        a=F[i&(ep==e)];c=o&(ep==e); l=c&(ph<0);r=c&(ph>0)
        if len(a)<20 or l.sum()<50 or r.sum()<50: continue
        D.append((np.nanmean(F[l],0)+np.nanmean(F[r],0))/2-np.nanmean(a,0));Fi.append(np.nanmean(F[c],0))
    if not D: print('no events',f);continue
    D=np.nansum(D,0);I=np.nansum(Fi,0);inap=(ap&2)>0
    xx,yy=np.meshgrid(np.arange(D.shape[1]),np.arange(D.shape[0]))
    sx,sy=w.all_world2pix([[ra+pm[0]/3.6e6*8/np.cos(np.radians(de)),de+pm[1]/3.6e6*8]],0)[0]
    c=lambda A,m:(np.nansum((A*xx)[m])/np.nansum(A[m]),np.nansum((A*yy)[m])/np.nansum(A[m]))
    print(f[18:23],'n',len(Fi),'depth in aperture ppm',round(np.nansum(D[inap])/np.nansum(I[inap])*1e6),'core3x3',round(np.nansum(D[(abs(xx-sx)<1.5)&(abs(yy-sy)<1.5)])/np.nansum(I[(abs(xx-sx)<1.5)&(abs(yy-sy)<1.5)])*1e6),'star xy',(round(sx,2),round(sy,2)),'cent img',np.round(c(I,inap),2),'cent diff',np.round(c(D,inap),2))
    if f==q.file.iloc[-1] or '-v' in sys.argv: print('diff (e/s)');print(np.array2string(np.round(D).astype(int),max_line_width=200)); print('img');print(np.array2string(np.round(I/len(Fi)).astype(int),max_line_width=200))
