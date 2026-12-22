"""TESS-SPOC full-frame light curves of one star at a fixed ephemeris: tic p t0 dur sectors"""
import sys,numpy as np,requests,io
from astropy.io import fits
t=int(sys.argv[1]);P,T0,D=map(float,sys.argv[2:5]);s16=f'{t:016d}';p='/'.join(s16[i:i+4] for i in range(0,16,4))
for s in map(int,sys.argv[5].split(',')):
    u=f'https://mast.stsci.edu/api/v0.1/Download/file?uri=mast:HLSP/tess-spoc/s{s:04d}/target/{p}/hlsp_tess-spoc_tess_phot_{s16}-s{s:04d}_tess_v1_lc.fits'
    r=requests.get(u,timeout=60)
    if r.status_code!=200:print(s,r.status_code);continue
    h=fits.open(io.BytesIO(r.content));d=h[1].data;print('S%d'%s,'CROWDSAP',h[1].header.get('CROWDSAP'),'FLFRCSAP',h[1].header.get('FLFRCSAP'),'TEFF',h[0].header.get('TEFF'),'RAD',h[0].header.get('RADIUS'))
    ok=(d['QUALITY']==0)&np.isfinite(d['PDCSAP_FLUX'])&np.isfinite(d['SAP_FLUX']);x=d['TIME'][ok];n=np.round((x-T0)/P);hh=x-T0-n*P
    for c in('SAP_FLUX','PDCSAP_FLUX'):
        f=d[c][ok].astype(float);o=[]
        for k in np.unique(n):
            i=(n==k)&(abs(hh)<D*.2);b=(n==k)&(abs(hh)>D*.75)&(abs(hh)<D*4)
            if i.sum()>=1 and b.sum()>4:
                q=np.polyfit(hh[b],f[b],1);o.append(1e6*(1-np.mean(f[i]/np.polyval(q,hh[i]))))
        print('  ',c,'mid-dip depth per transit',np.round(o).astype(int),'mean',round(np.mean(o)))
    for w in('MOM_CENTR1','MOM_CENTR2'):
        f=d[w][ok].astype(float);a=abs(hh)<D*.35;b=(abs(hh)>D*.75)&(abs(hh)<D*4);print('  ',w,'shift in dip (pix) %.4f +- %.4f'%(np.nanmean(f[a])-np.nanmean(f[b]),np.nanstd(f[b])/a.sum()**.5))
