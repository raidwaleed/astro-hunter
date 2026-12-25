import sys; sys.path.insert(0,'/home/user/astro-hunter/swarm_wow_2026_12')
from tools import *
import os
sys.path.insert(0,'.'); from geo import geom
from scipy.stats import f as Fd
s=gaia("select source_id,number_mp from gaiadr4.sso_source where number_mp in (69235,230476)")
d=gaia("select source_id,transit_id,epoch,epoch_utc,g_mag,g_mag_reduced,g_flux,g_flux_error,phase_angle,x_gaia,y_gaia,z_gaia from gaiadr4.sso_observation where source_id in (%s)"%','.join(map(str,s.source_id))).merge(s,on='source_id')
for n,f1 in ((230476,23.39015),):
    q=d[(d.number_mp==n)&d.g_mag.notna()].groupby('transit_id').agg(t=('epoch','mean'),m=('g_mag','first'),fl=('g_flux','first'),fe=('g_flux_error','first')).reset_index()
    h,r=geom(n); g=np.array([[float(x[0]),float(x[3]),float(x[5]),float(x[8]),float(x[10])] for x in r]); jd=q.t+2455197.5
    R,D,a=(np.interp(jd,g[:,0],g[:,k]) for k in (1,2,3)); lam=np.radians(np.interp(jd,g[:,0],np.unwrap(g[:,4],period=360)))
    t=jd-D/173.1446-2457000; y=q.m-5*np.log10(R*D); e=np.sqrt((1.0857*q.fe/q.fl)**2+.03**2).values; N=np.c_[np.ones(len(q)),a,np.cos(2*lam),np.sin(2*lam)]/e[:,None]; Y=(y/e).values; Q,_=np.linalg.qr(N); Y=Y-Q@(Q.T@Y); c0=Y@Y
    fs=np.arange(14,40,.0002); C=np.empty(len(fs))
    for i,f in enumerate(fs):
        A=np.c_[np.cos(2*np.pi*f*t),np.sin(2*np.pi*f*t)]/e[:,None]; A=A-Q@(Q.T@A); b=np.linalg.solve(A.T@A,A.T@Y); C[i]=c0-b@(A.T@Y)
    nr=abs(fs-f1)<.003; i=np.where(nr)[0][C[nr].argmin()]; n_=len(q); lpf=lambda c:(n_-6)/2*np.log10(c/c0)
    f=fs[i];A=np.c_[np.cos(2*np.pi*f*t),np.sin(2*np.pi*f*t)]/e[:,None];A=A-Q@(Q.T@A);b=np.linalg.solve(A.T@A,A.T@Y)
    print(n,'transits',n_,'chi0 %.0f'%c0,'near f1: f %.4f chi %.0f lp %.1f p2p %.2f rank %d of peaks'%(f,C[i],lpf(C[i]),2*np.hypot(*b),1+((C<C[i])&~nr).sum()),'global best f %.4f lp %.1f'%(fs[C.argmin()],lpf(C.min())),'median err',np.median(e))
