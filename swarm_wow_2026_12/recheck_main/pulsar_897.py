import numpy as np,sys
from astropy.io import fits
from astropy.wcs import WCS
D='/tmp/claude-0/s/692694774942/scratchpad/puls/raw/'
RA,DE=281.2871,-3.0797
rng=np.random.default_rng(7)
def load(o):
    h=fits.open(D+o+'.fits.gz')['EVENTS'];hd=h.header;d=h.data
    n={hd[f'TTYPE{i}'].lower():i for i in range(1,hd['TFIELDS']+1)}
    ix,iy=n['x'],n['y']
    w=WCS(naxis=2);w.wcs.ctype=['RA---TAN','DEC--TAN'];w.wcs.crval=[hd[f'TCRVL{ix}'],hd[f'TCRVL{iy}']]
    w.wcs.crpix=[hd[f'TCRPX{ix}'],hd[f'TCRPX{iy}']];w.wcs.cdelt=[hd[f'TCDLT{ix}'],hd[f'TCDLT{iy}']]
    x0,y0=w.wcs_world2pix([[RA,DE]],1)[0]
    r=np.hypot(d['x']-x0,d['y']-y0)*.492
    print(o,hd['DATE-OBS'],'exp',hd['EXPOSURE'],'frame',hd.get('TIMEDEL'),hd.get('EXPTIME'),'ccds',hd.get('DETNAM'),'off-axis arcmin',round(np.hypot(x0-hd[f'TCRPX{ix}'],y0-hd[f'TCRPX{iy}'])*.492/60,2))
    return hd,d,r,x0,y0
def z2(t,f):
    out=np.empty(len(f))
    for i in range(0,len(f),4000):
        p=2*np.pi*np.outer(f[i:i+4000],t);out[i:i+4000]=2/len(t)*(np.cos(p).sum(1)**2+np.sin(p).sum(1)**2)
    return out
for o in('11232','11801'):
    hd,d,r,x0,y0=load(o);E=d['energy'];g=(E>500)&(E<8000)
    s=g&(r<7);b=g&(r>12)&(r<30);area=49/(900-144)
    print('  src',s.sum(),'bkg expected',round(b.sum()*area,1))
    if o=='11232':
        t=d['time'][s];t0=t.min();T=t.max()-t0;tt=t-t0
        f=np.arange(1/2000,1/6.5,1/(4*T));z=z2(tt,f);k=z.argmax()
        far=np.abs(f-f[k])>3/T
        print('  best P %.4f s Z2 %.1f  next independent %.1f at %.3f s; N freq %d; single-source chance %.1e'%(1/f[k],z[k],z[far].max(),1/f[far][z[far].argmax()],len(f),len(f)*np.exp(-z[k]/2)))
        fr=np.unique(d['time'][d['ccd_id']==np.bincount(d['ccd_id'][s]).argmax()])-t0
        m=[z2(rng.choice(fr,len(tt)),f).max() for _ in range(60)];print('  null random frames max',np.round(max(m),1),'median',np.round(np.median(m),1))
        # other sources: strongest background circles
        ph=(tt*f[k])%1;print('  profile 8 bins',np.histogram(ph,8,(0,1))[0],'pulsed fraction ~%.2f'%np.sqrt(2*(z[k]-2)/len(tt)))
        for nm,q in(('first half',tt<T/2),('second half',tt>=T/2),('0.5-2.5',E[s]<2500),('2.5-8',E[s]>=2500)):print('  ',nm,q.sum(),'Z2 %.1f'%z2(tt[q],f[k:k+1])[0])
        print('  median energy',np.median(E[s]),'core r<3:',(g&(r<3)).sum(),'distinct chip pixels',len(set(zip(d['chipx'][s],d['chipy'][s]))))
        tb=d['time'][b]-t0;print('  bkg annulus Z2 at P %.1f (n=%d)'%(z2(tb,f[k:k+1])[0],len(tb)))
        # whole chip at that period: instrumental?
        c=g&(d['ccd_id']==np.bincount(d['ccd_id'][s]).argmax())&(r>30);tc=d['time'][c]-t0;ff=f[k]+np.arange(-8,9)/(4*T);print('  whole chip max Z2 near P %.1f (n=%d)'%(z2(tc,ff).max(),c.sum()))
        # scan other bright sources for same period
        X,Y=d['x'][g],d['y'][g];H,xe,ye=np.histogram2d(X,Y,bins=[np.arange(X.min(),X.max(),10),np.arange(Y.min(),Y.max(),10)])
        top=np.argwhere(H>=25);res=[]
        for a,bb in top[:400]:
            q=g&(np.hypot(d['x']-xe[a]-5,d['y']-ye[bb]-5)*.492<5)&(r>10)
            if q.sum()>25: res.append((z2(d['time'][q]-t0,ff).max(),q.sum()))
        res.sort(reverse=True);print('  other bright spots',len(res),'top Z2 near P',[(round(a,1),int(n)) for a,n in res[:4]])
