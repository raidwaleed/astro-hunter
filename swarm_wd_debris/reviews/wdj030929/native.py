"""Exploratory SPHEREx DR1 local point-source fits. No official SPHEREx source products."""
import numpy as np, pandas as pd
from pathlib import Path
from astropy.io import fits
from astropy.wcs import WCS
from astropy import log
from astropy.time import Time
from scipy.ndimage import map_coordinates
from scipy.interpolate import RegularGridInterpolator
log.setLevel('ERROR')
sky=pd.read_csv('inputs/dr10-field.csv').sort_values('sep').reset_index(drop=True)
assert sky.objid[0]==3536
# Nominal, expanded (all DR10 sources within 12.5 arcsec) and sparse scenes.
core=np.isin(sky.objid,[3536,3487,3503,3425,3677,3596,3719,3398,3756,3555,3751])
more=core|(sky.sep<12.5)
few=np.isin(sky.objid,[3536,3487,3425,3719,3555])
def fit(fn):
    with fits.open(fn) as h:
        hdr=h['IMAGE'].header
        t=hdr['MJD-AVG']
        ep=Time(t,format='mjd').jyear-2016
        result=dict(frame=fn.name,mjd=t,detector=hdr['DETECTOR'],fwhm=hdr['PSF_FWHM'],status='OK')
        if hdr['L2DQAFLG']!='Pass' or hdr['L1DQAFLG']!='Pass' or not hdr['ASTRONETSOLVED']:
            return dict(result,status='quality')
        w=WCS(hdr).celestial
        ra,dec=sky.ra.to_numpy().copy(),sky.dec.to_numpy().copy()
        for idx,pma,pmd in [(0,29.231,55.675),(7,8.400,2.864)]:
            ra[idx]+=ep*pma/3.6e6/np.cos(np.deg2rad(dec[idx]));dec[idx]+=ep*pmd/3.6e6
        x,y=w.world_to_pixel_values(ra,dec)
        # Exact use of FITS WCS lookup for wavelength, with cross-check via linear interpolation.
        xt=x[0]+1-hdr['CRPIX1W']+hdr['CRVAL1W'];yt=y[0]+1-hdr['CRPIX2W']+hdr['CRVAL2W']
        tab=h['WCS-WAVE'].data[0]
        if not(1<=xt<=2040 and 1<=yt<=2040):return dict(result,status='edge')
        wave,bw=RegularGridInterpolator((tab['Y'],tab['X']),tab['VALUES'])([[yt,xt]])[0]
        wave2,bw2=WCS(hdr,h,key='W').wcs_pix2world([[x[0],y[0]]],0)[0]
        assert abs(wave-wave2)<.0001
        ps=h['EPSF'].data
        dst=np.hypot(xt-1-ps['XCENTER'],yt-1-ps['YCENTER'])
        p=ps[np.argmin(dst)]
        result.update(wave=wave,bw=bw,check_psf_wave=p['CWAVE'])
        if not np.isfinite(wave) or wave<=0 or abs(p['CWAVE']-wave)>.16:return dict(result,status='lambda')
        # Local plate scale from Jacobian. 1 MJy/sr corresponds to 10^12 microJy / sr.
        ra2,dec2=w.pixel_to_world_values([x[0],x[0]+1,x[0]],[y[0],y[0],y[0]+1])
        jac=np.deg2rad(np.array([(ra2[1:]-ra2[0])*np.cos(np.deg2rad(dec2[0])),dec2[1:]-dec2[0]]))
        fac=1.e12*abs(np.linalg.det(jac))
        result.update(area_scale=fac)
        dat=(h['IMAGE'].data.astype(float)-h['ZODI'].data)*fac
        sig=np.sqrt(np.maximum(h['VARIANCE'].data,0))*fac
        flags=h['FLAGS'].data
        yy,xx=np.indices(dat.shape)
        r=np.hypot(xx-x[0],yy-y[0])
        good=((flags&~(1<<21))==0)&np.isfinite(dat+sig)&(sig>0)
        if not good[np.unravel_index(np.argmin(r),r.shape)] or good[r<1.6].mean()<.65:return dict(result,status='core masked')
        if min(x[0],y[0],dat.shape[1]-x[0]-1,dat.shape[0]-y[0]-1)<5.1:return dict(result,status='edge')
        step=h['EPSF'].header['OVSMPX']
        assert step==h['EPSF'].header['OVSMPY']==5
        def stamp(epsf,s,t):
            z=map_coordinates(epsf,[16+(yy-t)*step,16+(xx-s)*step],order=3,mode='constant',cval=0)
            return z/z.sum()
        def design(epsf,x=x,y=y):
            return np.stack([stamp(epsf,s,t) for s,t in zip(x,y)],axis=-1)
        A=design(p['EPSF'])
        def solve(which,matrix=A,radius=5.1,plane=True,maskbright=False):
            mask=good&(r<radius)
            if maskbright:
                mask&=(np.hypot(xx-x[19],yy-y[19])>2.0)
            cols=matrix[mask][:,which]
            skycols=[np.ones(mask.sum())]+([xx[mask]-x[0],yy[mask]-y[0]] if plane else [])
            X=np.column_stack([cols,*skycols])/sig[mask,None]
            b=dat[mask]/sig[mask]
            coeff,_,rank,_=np.linalg.lstsq(X,b,rcond=None)
            if rank!=len(coeff) or len(b)<=rank:return np.nan,np.nan,np.nan,np.nan,np.nan,np.nan
            var=np.linalg.inv(X.T@X)
            std=np.sqrt(var[0,0])
            score=np.sum((X@coeff-b)**2)/(len(b)-rank)
            return coeff[0],std,score,coeff[np.where(sky.objid.to_numpy()[which]==3425)[0][0]],coeff[1],(np.nan if maskbright else coeff[np.where(sky.objid.to_numpy()[which]==3555)[0][0]])
        flux,err,chi,comp,ext,bright=solve(core)
        assert sky.objid[19]==3555
        am=core.copy();am[19]=False
        changed=solve(am,maskbright=True)
        omit=core.copy();omit[1]=False
        static=A.copy()
        sx,sy=w.world_to_pixel_values(sky.ra[0],sky.dec[0])
        static[:,:,0]=stamp(p['EPSF'],sx,sy)
        # Idealized ability to separate two positions. Compare the expected noiseless
        # moving signal with its closest projection onto the stationary model space.
        keep=good&(r<5.1)
        def geom(which):
            col=which[keep][:,core]
            return np.column_stack((col,np.ones(keep.sum()),xx[keep]-x[0],yy[keep]-y[0]))/sig[keep,None]
        x1,x0=geom(A),geom(static)
        expected=np.interp(wave,[1.65,2.15,3.4,4.6,5.05],[40,50,68,81,81])
        ideal=expected*x1[:,0]
        def rss(z,b):return float(np.linalg.norm(b-z@np.linalg.lstsq(z,b,rcond=None)[0])**2)
        sample=dat[keep]/sig[keep]
        # Try seven directions separated by 45 deg with same displacement as Gaia.
        # Also include a fixed excess with a small moving photospheric contribution.
        rel=np.cos(np.deg2rad(dec[0]))
        for angle in range(0,360,45):
            phi=np.deg2rad(angle)
            east,north=(ra[0]-sky.ra[0])*rel,dec[0]-sky.dec[0]
            xxp,yyp=w.world_to_pixel_values(sky.ra[0]+(east*np.cos(phi)-north*np.sin(phi))/rel,sky.dec[0]+east*np.sin(phi)+north*np.cos(phi))
            rotated=static.copy();rotated[:,:,0]=stamp(p['EPSF'],xxp,yyp)
            result['turn_%03d'%angle]=rss(x0,sample)-rss(geom(rotated),sample)
        for name,scene in [('many',more),('few',few),('mask',am)]:
            region=keep.copy()
            if name=='mask':region&=(np.hypot(xx-x[19],yy-y[19])>2)
            def proj(obj):
                mat=np.column_stack([obj[region][:,scene],np.ones(region.sum()),xx[region]-x[0],yy[region]-y[0]])
                return rss(mat/sig[region,None],dat[region]/sig[region])
            result['delta_'+name]=proj(static)-proj(A)
        photosphere=20.93*(2.15/wave)**2
        mix=x0.copy()
        mix[:,0]+=min(1.,photosphere/expected)*(x1[:,0]-x0[:,0])
        result['delta_mixture']=rss(mix,sample)-rss(x1,sample)
        result.update(ideal_sq=rss(x0,ideal), observed_improvement=rss(x0,sample)-rss(x1,sample),
                      expected_microJy=expected,delta_pix=np.hypot(x[0]-sx,y[0]-sy),
                      compare_core=good[np.hypot(xx-x[7],yy-y[7])<1.5].mean())
        result.update(flux=flux,err=err,chi=chi,comp=comp,ext=ext,bright=bright,expanded=solve(more)[0],
                      masked=changed[0],chi_masked=changed[2],no_galaxy=solve(omit)[0],
                      sparse=solve(few)[0],fixed=solve(core,static)[0],constant=solve(core,plane=False)[0],
                      smaller=solve(core,radius=4.4)[0],altpsf=solve(core,design(ps[np.argsort(dst)[1]]['EPSF']))[0])
        return result
def measure():
    df=pd.DataFrame([fit(fn) for fn in sorted(Path('compact').glob('*.fits'))])
    df.to_csv('individual.csv',index=False)
    print(df.status.value_counts())
    df=df[df.status=='OK']
    assert np.allclose(df.observed_improvement,df.turn_000)
    print('geometry checks',df.filter(regex='^turn_|^delta_').sum())
    print(df.groupby('detector')[['wave','area_scale','flux','err','chi','comp','bright','ext']].median().round(2))
    print('total squared model distance, observed delta chi-square',df.ideal_sq.sum(),df.observed_improvement.sum())
    rows=[]
    for lo,hi in [(1.65,1.99),(1.8,2.4),(2,2.35),(2.4,3.2),(3.2,3.85),(3.85,5.05),(4.2,5.05)]:
        subset=df[(df.wave>=lo)&(df.wave<hi)]
        if not len(subset):continue
        vals=dict(lo=lo,hi=hi,N=len(subset),wave=subset.wave.median(),med_noise=subset.err.median(),iqr_low=subset.flux.quantile(.25),iqr_high=subset.flux.quantile(.75))
        keys=['flux','expanded','sparse','fixed','constant','smaller','altpsf','comp','ext','bright','chi','masked','chi_masked','no_galaxy']
        for lab in keys:vals[lab]=subset[lab].median()
        vals['ncompok']=sum(subset.compare_core==1)
        vals['control_clear']=subset[subset.compare_core==1].comp.median()
        vals['target_clear']=subset[subset.compare_core==1].flux.median()
        vals['campaign1']=subset[subset.mjd<60950].flux.median()
        vals['campaign2']=subset[subset.mjd>=60950].flux.median()
        rows.append(vals)
    b=pd.DataFrame(rows);print(b.round(2).to_string(index=False))
    b.to_csv('binned.csv',index=False)
if __name__=='__main__':measure()

