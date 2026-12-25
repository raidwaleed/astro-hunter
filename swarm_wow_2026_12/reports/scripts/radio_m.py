from astropy.io import fits; from astropy.wcs import WCS; import numpy as np
P=[('galaxy',224.60141,-37.50304),('neighbour',224.6073,-37.5081)]
for n,b in (('nvss',45),('sumss',56),('racslow',15),('racsmid',11)):
    h=fits.open(f'raw/{n}.fits')[0]; d=np.squeeze(h.data).astype(float)*1e3; w=WCS(h.header).celestial; yy,xx=np.indices(d.shape); o=[]
    for (l,ra,dec) in P:
        x,y=w.world_to_pixel_values(ra,dec); r=np.hypot(xx-x,yy-y); m=r<=4; o.append((l,round(d[int(round(float(y))),int(round(float(x)))],2),'max<4"',round(np.nanmax(d[m]),2)))
        if l=='galaxy': bg=d[r>70]; med=np.nanmedian(bg); s=1.4826*np.nanmedian(abs(bg-med))
    print(n,h.header.get('BUNIT'),o,'rms',round(s,2),'median',round(med,2))
