import json,glob,requests,sys,pandas as pd,warnings;warnings.filterwarnings('ignore')
from fit import *
from astropy.io import fits;from astropy.wcs import WCS;from scipy.ndimage import gaussian_filter
from PIL import Image
rows=load('2026 DE92')+[tuple(p) for p in json.load(open('de92_2014.json'))]
# CFHT measure each frame
def meas(im,w,ra,de,s=1.6,R=3.):
    x,y=w.all_world2pix(ra,de,0);px=abs(np.sqrt(abs(np.linalg.det(w.pixel_scale_matrix))))*3600;h=int(26/px)
    xi,yi=int(round(float(x))),int(round(float(y)))
    if xi<h or yi<h or xi>=im.shape[1]-h or yi>=im.shape[0]-h: return None
    c=im[yi-h:yi+h+1,xi-h:xi+h+1].astype(float);c=np.nan_to_num(c-np.nanmedian(c));g=gaussian_filter(c,s);n=1.4826*np.median(abs(g-np.median(g)))
    yy,xx=np.mgrid[-h:h+1,-h:h+1];m=np.hypot(xx,yy)*px<R;j=np.unravel_index(np.where(m,g,-9e9).argmax(),g.shape)
    k=(np.hypot(yy-yy[j],xx-xx[j])<3)&(g>0);cx=(g*xx*k).sum()/(g*k).sum();cy=(g*yy*k).sum()/(g*k).sum();r=w.all_pix2world(xi+cx,yi+cy,0)
    return g[j]/n,float(r[0]),float(r[1]),c/ (n*4),g/n
F=fit(rows);out=[]
def pred(jd,FF,c='W84'):
    O,t=obspos(np.array([jd]),c);q=predict(FF['s'],FF['ep'],O,t);return q[0][0],q[1][0]
im=[]
for fn in sorted(glob.glob('dl/cfht/*.fits')):
    for h in fits.open(fn)[1:]:
        if h.data is None or min(h.data.shape)<100: continue
        w=WCS(h.header);H=h.header;jd=Time('2016-04-05T'+{'1917334':'08:13:57','1917335':'08:15:27','1917336':'08:16:56'}[fn[8:15]]).jd;p=pred(jd,F);r=meas(h.data,w,*p,R=4)
        if r: print('CFHT',fn[8:15],'S/N %.1f'%r[0],'off" %.2f %.2f'%((r[1]-p[0])*3600,(r[2]-p[1])*3600),r[1:3]);im.append((r[4],h.header));out.append((jd,r[1],r[2]))
ra,de=np.mean([o[1] for o in out]),np.mean([o[2] for o in out])
rows.append((out[1][0],ra,de,.2,.2,'W84'));F=fit(rows);Y=cl(F,1000,infl=False);A=np.array(rv2el(Y[:,:3].T,Y[:,3:].T));print('chi2 %.1f/%d'%(F['chi2'],F['dof']),A[:,0].round(4),A[:,1:].std(1).round(4))
json.dump(rows,open('de92_rows.json','w'))
def q(d,p,fil):
    from astropy.io.votable import parse_single_table;import io
    for _ in range(3):
        try:
            r=requests.get('https://datalab.noirlab.edu/sia/calibrated_all',params={'POS':f'{p[0]:.4f},{p[1]:.4f}','SIZE':'0.35,0.35','VERB':'2','FORMAT':'ALL'},timeout=30);T=parse_single_table(io.BytesIO(r.content)).to_table(use_names_over_ids=True).to_pandas();break
        except Exception: T=None
    if T is None: print('fail',d);return []
    return T[T.date_obs.str.startswith(d)&(T.proctype=='InstCal')&(T.prodtype=='image')]
for d in sys.argv[1:]:
    jd=Time(d+'T03:00').jd;p=pred(jd,F);T=q(d,p,0);print(d,len(T))
    for r in list({(x.date_obs,re_):x for x in T.itertuples() for re_ in [x.access_url.split('extn=')[1][:3]]}.values()) if len(T) else []:
        jd=Time(r.date_obs[:23]).jd+float(r.exptime)/2/86400;p=pred(jd,F);u=r.access_url.split('&POS')[0]+f'&POS={p[0]:.5f},{p[1]:.5f}&SIZE=0.02,0.02'
        try:
            c=requests.get(u,timeout=30);import io;h=[x for x in fits.open(io.BytesIO(c.content)) if x.data is not None][0]
        except Exception as ex: continue
        if min(h.data.shape)<60: continue
        w=WCS(h.header);m=meas(h.data,w,*p,R=2.5) 
        if m: print(d,r.date_obs[11:19],r.obs_bandpass,r.exptime,'S/N %.1f'%m[0],'off" %.2f %.2f'%((m[1]-p[0])*3600,(m[2]-p[1])*3600),flush=True)
