import sys; sys.path.insert(0,'/home/user/astro-hunter/swarm_wow_2026_12')
from tools import *
from astropy.io import fits; from astropy.wcs import WCS
import concurrent.futures as cf
ra,de=224.60141,-37.50304; O=WORK+'/recheck/radio/'
def h2f(n,h):
    b=get('https://alasky.cds.unistra.fr/hips-image-services/hips2fits',{'hips':h,'ra':ra,'dec':de,'fov':0.25,'width':450,'height':450,'projection':'TAN','format':'fits'},timeout=50,tries=2); open(O+n+'.fits','wb').write(b); return len(b)
H={'RACSlow_h':'CSIRO/P/RACS/low/I','RACSmid_h':'CSIRO/P/RACS/mid/I','NVSS_h':'CDS/P/NVSS','SUMSS_h':'CDS/P/SUMSS'}
with cf.ThreadPoolExecutor(3) as x:
    f={x.submit(h2f,*i):i for i in H.items()}
    for q in cf.as_completed(f):
        try: print(f[q],q.result(),flush=True)
        except Exception as e: print(f[q],'FAILED',repr(e)[:160],flush=True)
for n in ('NVSS','SUMSS','TGSS','RACSlow_h','RACSmid_h'):
    try:
        h=fits.open(O+n+'.fits')[0]; a=np.squeeze(h.data).astype(float); w=WCS(h.header).celestial; x0,y0=w.all_world2pix([[ra,de]],0)[0]; px=abs(w.wcs.cdelt[1])*3600 if w.wcs.has_cd() is False else 0
        from astropy.wcs.utils import proj_plane_pixel_scales as pp; px=pp(w)[1]*3600
        yy,xx=np.indices(a.shape); rr=np.hypot(xx-x0,yy-y0)*px; m=rr<20; k=np.nanargmax(np.where(m,a,-9)); py,pxx=np.unravel_index(k,a.shape)
        bg=a[(rr>60)]; med=np.nanmedian(bg); sig=1.4826*np.nanmedian(abs(bg-med)); print(f"{n:10s} px {px:.1f}\" unit {h.header.get('BUNIT')} peak<20\" {1e3*a.flat[k]:.2f}m at {rr.flat[k]:.1f}\" rms {1e3*sig:.2f}m field max {1e3*np.nanmax(bg):.1f}m",flush=True)
    except Exception as e: print(n,'FAILED',repr(e)[:160],flush=True)
