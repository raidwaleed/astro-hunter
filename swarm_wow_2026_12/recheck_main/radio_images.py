from astropy.io import fits; from astropy.wcs import WCS; import numpy as np,sys
ra,dec=224.6014,-37.5030
for n in ('nvss','sumss'):
    h=fits.open(f'raw/{n}.fits')[0]; w=WCS(h.header).celestial; d=np.squeeze(h.data).astype(float)
    x,y=w.world_to_pixel_values(ra,dec); yy,xx=np.indices(d.shape); s=abs(w.wcs.cdelt[1])*3600; r=np.hypot(xx-x,yy-y)*s
    m=np.nanmax(np.where(r<30,d,-9)); j=np.unravel_index(np.nanargmax(np.where(r<60,d,-9)),d.shape); rr,dd=w.pixel_to_world_values(j[1],j[0])
    bg=d[(r>150)&(r<800)]; sg=1.4826*np.nanmedian(abs(bg-np.nanmedian(bg)))
    print(n,'peak mJy',round(m*1e3,1),'noise',round(sg*1e3,2),'peak offset arcsec dRA,dDec',round((rr-ra)*3600*np.cos(np.radians(dec)),1),round((dd-dec)*3600,1))
