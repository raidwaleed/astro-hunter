"""Recompute the original location statistic by residual projection. Fit a common position as a nuisance parameter."""
from pathlib import Path
import numpy as np, pandas as pd
from scipy.ndimage import map_coordinates
import sys
# Import only the setup of the frozen routine. Digest checked before use.
import hashlib
orig=Path('native.py').read_bytes()
assert hashlib.sha256(orig).hexdigest()=='6faf17897afb2aac1650c74f56bd6e864aec4239cb9d4c7f1271d0c4968b0824'
ns={}
exec(orig.decode().split('        # Idealized ability')[0]+'        return locals()\n',ns)
setup=ns['fit']
pm=np.array([.029231,.055675])
grid=np.mgrid[-1:1.001:.1,-1:1.001:.1].reshape(2,-1).T
mid=np.argmin(np.linalg.norm(grid,axis=1))
def models(w,ra0,dec0,offsets,epsf,xx,yy):
    x,y=w.world_to_pixel_values(ra0+offsets[:,0]/(3600*np.cos(np.deg2rad(dec0))),dec0+offsets[:,1]/3600)
    vec=map_coordinates(epsf,[16+5*(yy[:,None]-y),16+5*(xx[:,None]-x)],order=3,mode='constant',cval=0.)
    return vec
def byframe(s,row):
    mask=s['good']&(s['r']<5.1)
    sig=s['sig'][mask]
    b=s['dat'][mask]/sig
    xx,yy=[s[k][mask] for k in ['xx','yy']]
    x,y=s['x'][0],s['y'][0]
    n=s['A'][mask][:,ns['core']][:,1:]
    N=np.column_stack((n,np.ones(len(xx)),xx-x,yy-y))/sig[:,None]
    q=np.linalg.qr(N,mode='reduced')[0]
    def residual(v):
        return v-q@(q.T@v)
    offsets=np.vstack([grid+pm*s['ep'],grid+pm*9.8])
    raw=models(s['w'],ns['sky'].ra[0],ns['sky'].dec[0],offsets,s['p']['EPSF'],xx,yy)
    # Normalization of the freely fitted PSFs does not affect their scores.
    R=residual(raw/sig[:,None])
    unit=R/np.linalg.norm(R,axis=0)
    old=residual(s['static'][mask][:,0]/sig)
    move=residual(s['A'][mask][:,0]/sig)
    F=row.expected_microJy
    def unitnorm(v):return v/np.linalg.norm(v)
    a=unitnorm(old)
    m=unitnorm(move)
    centers=[a,m,unit[:,mid+len(grid)]]
    asg=np.linalg.norm(old)
    msg=np.linalg.norm(move)
    ph=min(1.,20.93*(2.15/s['wave'])**2/F)
    blend=old*(1-ph)+move*ph
    gain=(b@unit)**2-(b@a)**2
    rec=dict(frame=row.frame,mjd=row.mjd,detector=row.detector,wave=row.wave,ep=s['ep'],sn_move=F*msg,sn_old=F*asg,sn_mix=F*np.linalg.norm(blend),
          corr=a@m,corr_mix=unitnorm(blend)@m,corr_center=centers[2]@m,
          old_delta=(b@m)**2-(b@a)**2,mix_delta=(b@m)**2-(b@unitnorm(blend))**2,
          center_delta=(b@m)**2-(b@centers[2])**2,old_sq=(F*msg)**2*(1-(a@m)**2),
          center_sq=(F*msg)**2*(1-(centers[2]@m)**2))
    assert abs(rec['old_sq']-row.ideal_sq)<1.e-7
    assert abs(rec['old_delta']-row.observed_improvement)<1.e-7
    assert abs(rec['mix_delta']-row.delta_mixture)<1.e-7
    assert abs(gain[mid]-rec['old_delta'])<1.e-6
    return rec,gain.reshape(2,-1)
def process(label,folder,table):
    profiles=[]; rows=[]
    df=pd.read_csv(table)
    for row in df[df.status=='OK'].itertuples():
        s=setup(Path(folder)/row.frame)
        assert 'A' in s
        r,gain=byframe(s,row)
        profiles.append(gain); rows.append(r)
    out=pd.DataFrame(rows)
    out.to_csv(label+'_geometry.csv',index=False)
    np.save(label+'_surface.npy',np.array(profiles))
    print(label,len(rows),out[['old_delta','old_sq','mix_delta','center_delta','center_sq']].sum().round(6).to_dict())
if __name__=='__main__':
    if len(sys.argv)<2 or 'first' in sys.argv:process('first','first','original.csv')
    if len(sys.argv)<2 or 'hold' in sys.argv:process('hold','compact','individual.csv')

