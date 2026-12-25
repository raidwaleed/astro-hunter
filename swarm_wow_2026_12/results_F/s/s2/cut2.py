from a2 import *
import base64,gzip,matplotlib;matplotlib.use('Agg');import matplotlib.pyplot as plt
from astropy.io import fits
from astropy.wcs import WCS
ra,dec=313.25438,4.17638
nb=cat(ra,dec,420,'atlas');nb['r']=3600*np.hypot((nb.ra_deg-ra)*np.cos(np.radians(dec)),nb.dec_deg-dec)
nb=nb[(nb.stdmag.between(12.3,14.6))&(nb.r>20)].sort_values('r');nb.to_csv('nb.csv',index=False);print(nb[['ra_deg','dec_deg','stdmag','color','r']].head(25).to_string())
d,g=prep(pd.read_csv('sdB_atlas_9712052597.csv',low_memory=False))
fig,ax=plt.subplots(2,4,figsize=(18,9))
picks=[]
for s in('b','mf'):
    q=g[(g.series==s)&(g.limiting_mag_local>15.5)].sort_values('yr')
    q=q[q.magcal_local_rms<.25]
    picks+= [q.iloc[0],q.iloc[1],q.iloc[-2],q.iloc[-1]]
for a,p in zip(ax.flat,picks):
    try:
        h=fits.open(io.BytesIO(gzip.decompress(base64.b64decode(call('cutout',plate_id=f'{p.series}{int(p.plate_number):05d}',solution_number=int(p.solution_number),center_ra_deg=ra,center_dec_deg=dec)))))
        hd=[q for q in h if q.data is not None][0];w=WCS(hd.header);im=hd.data.astype(float)
        X,Y=w.all_world2pix(ra,dec,0);px=abs(np.linalg.det(w.pixel_scale_matrix))**.5*3600;s=int(330/px)
        x0,y0=int(X),int(Y);xa,ya=max(0,x0-s),max(0,y0-s);sub=im[ya:y0+s,xa:x0+s]
        a.imshow(sub,cmap='gray_r' if np.median(sub)<np.mean(sub) else 'gray',origin='lower',vmin=np.percentile(sub,1),vmax=np.percentile(sub,99.8));a.plot(X-xa,Y-ya,'o',mfc='none',mec='r',ms=24)
        for _,r in nb[nb.r<330].head(20).iterrows():
            u,v=w.all_world2pix(r.ra_deg,r.dec_deg,0);a.text(u-xa+4,v-ya+4,f'{r.stdmag:.1f}',color='b',fontsize=9)
    except Exception as e: a.set_xlabel(repr(e)[:80])
    a.set_title(f'{p.series}{int(p.plate_number)} {p.yr:.1f} m={p.m:.2f} lim {p.limiting_mag_local:.1f}')
plt.tight_layout();plt.savefig('cut2.png',dpi=65)
