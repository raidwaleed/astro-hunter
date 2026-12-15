"""Local negative controls for the SPHEREx position comparison using a uniform alternative scene."""
import pandas as pd,numpy as np,sys
from geometry import setup,models,pm
from pathlib import Path
from scipy.interpolate import RegularGridInterpolator
c=pd.read_csv('inputs/local.csv')
c['w1']=c.flux_w1*3.631
c['w2']=c.flux_w2*3.631
c['priority']=np.maximum.reduce([c.w1,c.w2,c.flux_z*3.631*.15])
sel=(c.sep<105)&(c.type=='PSF')&(c.ref_epoch==2016)&(c.ref_id>10**13)&(c.ruwe<1.4)&(c.w1.between(20,300))&(c.fracflux_w1<.8)
assert c.objid[0]==3536 and sel[0]
def neighbors(i):
    d=np.hypot((c.ra-c.ra[i])*np.cos(np.deg2rad(c.dec[i]))*3600,(c.dec-c.dec[i])*3600)
    ids=c[(d>0)&(d<37)&(c.priority>=8)].sort_values('priority',ascending=False).head(14).index.to_list()
    return [i]+ids
scenes={i:neighbors(i) for i in c.index[sel]}
def score(s,i,ids):
    cat=c.loc[ids]
    ep=s['ep']; w=s['w']
    ra=cat.ra.to_numpy()+ep*cat.pmra.to_numpy()/3.6e6/np.cos(np.deg2rad(cat.dec.to_numpy()))
    dec=cat.dec.to_numpy()+ep*cat.pmdec.to_numpy()/3.6e6
    if i==0:ra[0]=cat.ra.iloc[0];dec[0]=cat.dec.iloc[0]
    # aperture centers follow the real stellar position, even for a moving target.
    x,y=w.world_to_pixel_values(ra[0],dec[0])
    if i==0:x,y=s['x'][0],s['y'][0]
    xx,yy=s['xx'],s['yy']
    if min(x,y,xx.shape[1]-x-1,xx.shape[0]-y-1)<5.1:return
    rad=np.hypot(xx-x,yy-y)
    if not s['good'][np.unravel_index(rad.argmin(),rad.shape)] or s['good'][rad<1.6].mean()<.65:return
    mask=s['good']&(rad<5.1)
    xx,yy=xx[mask],yy[mask]
    xt,yt=x+1-s['hdr']['CRPIX1W']+s['hdr']['CRVAL1W'],y+1-s['hdr']['CRPIX2W']+s['hdr']['CRVAL2W']
    if not(1<=xt<=2040 and 1<=yt<=2040):return
    tab=s['tab']
    wave=RegularGridInterpolator((tab['Y'],tab['X']),tab['VALUES'])([[yt,xt]])[0,0]
    ps=s['ps']
    d=np.hypot(xt-1-ps['XCENTER'],yt-1-ps['YCENTER'])
    p=ps[d.argmin()]
    if not np.isfinite(wave) or wave<=0 or abs(p['CWAVE']-wave)>.16 or d.min()>75:return
    offset=np.column_stack(((ra-ra[0])*np.cos(np.deg2rad(dec[0])),dec-dec[0]))*3600
    trial=np.vstack([offset,ep*pm])
    A=models(w,ra[0],dec[0],trial,p['EPSF'],xx,yy)
    sig=s['sig'][mask]
    X=np.column_stack([A[:,1:-1],np.ones(len(xx)),xx-x,yy-y])/sig[:,None]
    b=s['dat'][mask]/sig
    u,sv,vh=np.linalg.svd(X,full_matrices=False)
    q=u[:,sv>sv[0]*1e-9]
    W=A[:,[0,-1]]/sig[:,None]
    R=W-q@(q.T@W)
    norms=np.linalg.norm(R,axis=0)
    if len(xx)<=q.shape[1]+1 or np.any(norms<1.e-7):return
    U=R/norms
    z0,z1=b@U
    return dict(objid=c.objid[i],w1=c.w1[i],sep=c.sep[i],wave=wave,frame=s['fn'].name,mjd=s['t'],detector=s['hdr']['DETECTOR'],
                z0=z0,z1=z1,delta=z1**2-z0**2,rho=U[:,0]@U[:,1],used_neighbors=len(ids)-1)
def run(label,folder,tab):
    rows=[]
    for f in pd.read_csv(tab).query('status=="OK"').frame:
        s=setup(Path(folder)/f)
        for i,ids in scenes.items():
            r=score(s,i,ids)
            if r is not None:rows.append(r)
    a=pd.DataFrame(rows)
    a.to_csv(label+'_local.csv',index=False)
    print(label,a.groupby('objid',sort=False).agg(sep=('sep','first'),W1=('w1','first'),frames=('delta','size'),score=('delta','sum'),median_SN=('z0','median')).round(2))
if __name__=='__main__':
    sc=c.loc[sel].copy()
    sc['neighbor_objids']=[' '.join(map(str,c.objid[scenes[i][1:]])) for i in sc.index]
    sc.to_csv('local_choice.csv',index=False)
    if len(sys.argv)<2 or 'first' in sys.argv:run('first','first','original.csv')
    if len(sys.argv)<2 or 'hold' in sys.argv:run('hold','compact','individual.csv')

