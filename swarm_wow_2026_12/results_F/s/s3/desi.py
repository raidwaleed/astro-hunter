import sys; sys.path.insert(0,'/home/user/astro-hunter/swarm_wow_2026_12'); from tools import *
import fsspec,numpy as np
from astropy.io import fits
for a,d in ((33.83208,-22.6151),):
    for t in range(2):
        try: print('L4',tap('noirlab',f"select targetid,mean_fiber_ra,mean_fiber_dec,z,zwarn,spectype,program from desi_dr1.zpix where 't'=q3c_radial_query(mean_fiber_ra,mean_fiber_dec,{a},{d},0.0028)",budget_s=30,cache=False).to_string(),flush=True); break
        except Exception as e: print('L4 FAIL',str(e)[:120],flush=True)
F=fsspec.filesystem('s3',anon=True) if 's3' in fsspec.available_protocols() else None
for n,tid,sv,pr,hp in (('P2447040',2305843020865478548,'main','backup',11112),('P31715',39627769289642115,'main','bright',27043)):
    u=f'public/dr1/spectro/redux/iron/healpix/{sv}/{pr}/{hp//100}/{hp}/coadd-{sv}-{pr}-{hp}.fits'
    try:
        with fsspec.open('https://data.desi.lbl.gov/'+u,block_size=2**20) as f:
            h=fits.open(f,lazy_load_hdus=True); fm=h['FIBERMAP'].data; i=np.where(fm['TARGETID']==tid)[0][0]; 
            ef=h['EXP_FIBERMAP'].data; print(n,'row',i,'MJD',ef['MJD'][ef['TARGETID']==tid],flush=True); o={}
            for b in 'BRZ': o[b+'w']=np.array(h[b+'_WAVELENGTH'].data); o[b+'f']=np.array(h[b+'_FLUX'].section[i,:]); o[b+'i']=np.array(h[b+'_IVAR'].section[i,:])
            np.savez(f'desi_{n}.npz',**o); print('ok',flush=True)
    except Exception as e: print(n,'FAIL',repr(e)[:200],flush=True)
