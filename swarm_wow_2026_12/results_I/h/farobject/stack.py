import sys,glob,numpy as np,warnings;warnings.filterwarnings('ignore')
from astropy.io import fits;from astropy.wcs import WCS
from scipy.ndimage import map_coordinates,gaussian_filter,median_filter
from fit import *
ext=sys.argv[1]
fs=sorted(glob.glob(f'dl/hits/*_{ext}.fits'));print(len(fs),'files')
PX=.263/3600;ra0,ra1=(161.28,161.575) if ext=='46' else (160.985,161.27);d0,d1=1.693,1.7545
c0=np.cos(np.radians(1.72));nx=int((ra1-ra0)*c0/PX);ny=int((d1-d0)/PX)
gx,gy=np.meshgrid(ra1-np.arange(nx)*PX/c0,d0+np.arange(ny)*PX)  # x increases to W
D=[];tm=[];Z=[];FW=[]
for fn in fs:
    h=[x for x in fits.open(fn) if x.data is not None][0];w=WCS(h.header)
    px,py=w.all_world2pix(gx.ravel(),gy.ravel(),0)
    im=h.data.astype('f4');b=~np.isfinite(im);im[b]=0
    v=map_coordinates(im,[py,px],order=3,cval=np.nan,prefilter=True).reshape(ny,nx).astype('f4')
    v-=np.nanmedian(v);D.append(v);Z.append(h.header.get('MAGZERO'));FW.append(h.header.get('FWHM'));tm.append(Time(h.header['DATE-OBS']).jd+h.header['EXPTIME']/2/86400)
D=np.array(D);tm=np.array(tm);night=np.floor(tm-.5+.0).astype(int);print('zp',np.round(Z,2),'fwhm',np.round(FW,2),'nights',np.unique(night,return_counts=True)[1])
# flux scale by zeropoint
Z=np.array(Z,float);D*=10**(-.4*(Z-30))[:,None,None]
S=[]
for k in range(len(D)):
    oth=night!=night[k];ref=np.nanmedian(D[oth],0);d=D[k]-ref
    n=1.4826*np.nanmedian(abs(d-np.nanmedian(d)))
    bright=gaussian_filter(np.nan_to_num(ref),1.5)>8*n  # mask near bright static sources
    d=np.where(np.isfinite(d)&~bright,np.clip(d,-15*n,15*n),0);W=(d!=0).astype('f4')
    s=(FW[k] or 4.5)/2.355;s=max(1.3,min(s,3))
    num=gaussian_filter(d,s);nn=1.4826*np.median(abs(num[W>0]-np.median(num[W>0])));S.append((num/nn,W,nn*4*np.pi*s*s/2))
SN=np.array([x[0]*x[1] for x in S],'f4');SN=np.clip(SN,-6,12);wt=np.array([1/x[2] for x in S]);print('5sig point depth (g)',np.round(30-2.5*np.log10(5*np.array([x[2]/1 for x in S])),2))
W=np.array([gaussian_filter(x[1],1)>.6 for x in S])
np.savez(f'stk_{ext}.npz',SN=SN.astype('f2'),W=W,wt=wt,tm=tm,night=night,ra1=ra1,d0=d0,PX=PX,c0=c0)
