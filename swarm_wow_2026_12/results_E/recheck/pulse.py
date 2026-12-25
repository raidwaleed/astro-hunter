import numpy as np,glob
from astropy.io import fits
from astropy.wcs import WCS
ra0,de0=281.2871,-3.0797
r=np.random.default_rng(3)
def grab(f):
    h=fits.open(f); e=h['EVENTS']; H=e.header; d=e.data
    i=[k for k in range(1,60) if H.get(f'TTYPE{k}','').lower()=='x'][0]; j=i+1
    w=WCS(naxis=2); w.wcs.crpix=[H[f'TCRPX{i}'],H[f'TCRPX{j}']]; w.wcs.cdelt=[H[f'TCDLT{i}'],H[f'TCDLT{j}']]; w.wcs.crval=[H[f'TCRVL{i}'],H[f'TCRVL{j}']]; w.wcs.ctype=['RA---TAN','DEC--TAN']
    x,y=w.wcs_world2pix([[ra0,de0]],1)[0]; en=(d['energy']>500)&(d['energy']<8000); rr=np.hypot(d['x']-x,d['y']-y)*.492
    print(f[8:],H['OBJECT'],'exp',H['EXPOSURE'],'TIMEDEL',H['TIMEDEL'],'datamode',H.get('DATAMODE'),'offaxis arcmin',np.hypot(x-H[f'TCRPX{i}'],y-H[f'TCRPX{j}'])*.492/60)
    return d,en,rr,H
def z2(t,f,n=2):
    o=np.zeros(len(f))
    for k in range(1,n+1):
        p=2*np.pi*k*np.outer(f,t); o+=np.cos(p).sum(1)**2+np.sin(p).sum(1)**2
    return 2*o/len(t)
for f in sorted(glob.glob('chandra/*evt2*')):
    d,en,rr,H=grab(f)
    for rad in (4,7,10):
        s=en&(rr<rad); b=en&(rr>20)&(rr<45); a=rad**2/(45**2-20**2); print(' r<%d" src %d bkg-expected %.1f'%(rad,s.sum(),b.sum()*a))
    if '11232' not in f: continue
    s=en&(rr<7); t=d['time'][s].astype(float); t-=t.min(); T=t.max(); td=H['TIMEDEL']
    print('ccd',set(d['ccd_id'][s]),'median E',np.median(d['energy'][s]),'span',T,'distinct frames',len(set(np.round(t/td))),'pixels',len(set(zip(d['chipx'][s],d['chipy'][s]))))
    fr=np.arange(1/2000,.5/td,1/T/4)
    def peak(tt):
        # frame-stamped times
        return max(z2(tt,c,1).max() for c in np.array_split(fr,40))
    zz=np.concatenate([z2(t,c,1) for c in np.array_split(fr,40)]); k=zz.argmax(); print('blind peak: P=%.4f Z2_1=%.1f of %d freqs; next independent peak %.1f'%(1/fr[k],zz[k],len(fr),zz[np.abs(fr-fr[k])>5/T].max()))
    ff=np.linspace(fr[k]-2/T,fr[k]+2/T,400); q=z2(t,ff,1); P=1/ff[q.argmax()]; print('refined P %.5f Z2_1 %.1f Z2_2 %.1f'%(P,q.max(),z2(t,ff,2).max()))
    # null: shift each event by a random whole number of frames within the exposure (keeps frame timing)
    nf=int(T/td); nul=[peak(r.integers(0,nf,len(t))*td) for _ in range(60)]; print('null max: median %.1f max %.1f'%(np.median(nul),max(nul)))
    # null 2: same number of real background / other-source photons
    bi=np.where(en&(rr>20)&(rr<90))[0]; nul2=[peak(d['time'][r.choice(bi,len(t),False)].astype(float)-d['time'].min()) for _ in range(60)]; print('bkg photons null: median %.1f max %.1f'%(np.median(nul2),max(nul2)))
    for lab,m in (('first half',t<T/2),('second half',t>=T/2)): print(lab,m.sum(),'Z2_1 at P',z2(t[m],np.array([1/P]),1).round(1))
    E=d['energy'][s]; [print(l,m.sum(),z2(t[m],np.array([1/P]),1).round(1)) for l,m in (('soft<2.5keV',E<2500),('hard',E>=2500))]
    bt=d['time'][bi].astype(float)-d['time'][s].min(); print('background',len(bt),'Z2_1 at P',z2(bt,np.array([1/P]),1).round(1))
    h=np.histogram((t/P)%1,10,(0,1))[0]; print('profile',h); print('per 5 ks',np.histogram(t,6)[0]); print('alias period',1/(1/td-1/P))
    print('dither 1000/707 s beat: P*',1000/P,707.1/P)
