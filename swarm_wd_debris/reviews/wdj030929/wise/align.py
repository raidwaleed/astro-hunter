"""Use local moving Gaia references to register each WISE exposure. No target pixels enter the registration."""
import csv,math,json,warnings,sys
from pathlib import Path
import numpy as np
from astropy.wcs import WCS,FITSFixedWarning
from astropy.io import fits
from astropy.coordinates import get_body_barycentric
from astropy.time import Time
from scipy.optimize import least_squares
warnings.simplefilter('ignore',FITSFixedWarning)
def source_table():
    lines=[l for l in open('raw/gaia.tsv') if not l.startswith('#') and l.strip()]
    allstars=list(csv.DictReader([lines[0]]+lines[3:],delimiter='\t'))
    target,=[s for s in allstars if s['Source']=='4646377710523903104']
    close,=[s for s in allstars if s['Source']=='4646377740587948160']
    refs=[]
    for s in allstars:
        if not s['pmRA'].strip() or not s['RUWE'].strip():continue
        if not 10.5<float(s['Gmag'])<16.15 or float(s['RUWE'])>1.5:continue
        dist=lambda p: math.hypot((float(s['RA_ICRS'])-float(p['RA_ICRS']))*.357,float(s['DE_ICRS'])-float(p['DE_ICRS']))*3600
        if dist(target)>295 or dist(target)<35:continue
        if any(p!=s and dist(p)<11 and float(p['Gmag'])<float(s['Gmag'])+3 for p in allstars):continue
        refs.append(s)
    stars=[target,close]+refs
    vals=np.array([[float(s[k]) for k in ['RA_ICRS','DE_ICRS','pmRA','pmDE','Plx']] for s in stars])
    return stars,vals
stars,vals=source_table()
def gaia(mjd):
    ra,de,px,py,par=vals.T
    t=Time(mjd,format='mjd',scale='utc')
    yr=(mjd-51544.5)/365.25+2000.
    X,Y,Z=get_body_barycentric('earth',t).xyz.value
    a,b=np.deg2rad(ra),np.deg2rad(de)
    east=px*(yr-2016)+par*(X*np.sin(a)-Y*np.cos(a))
    north=py*(yr-2016)+par*((X*np.cos(a)+Y*np.sin(a))*np.sin(b)-Z*np.cos(b))
    return ra+east/3.6e6/np.cos(b),de+north/3.6e6,yr,east[0]/1000,north[0]/1000
def stamp(d,x,y,k):
    i,j=round(x),round(y)
    if i<k or j<k or i>=d.shape[1]-k or j>=d.shape[0]-k:return None
    by,bx=np.mgrid[-k:k+1,-k:k+1]
    return np.stack([i+bx-x,j+by-y,d[j+by,i+bx]]).reshape(3,-1)
def scatter(v):
    return 1.4826*np.nanmedian(np.abs(v-np.nanmedian(v)))
def ref(d,x,y,sigma):
    im=stamp(d,x,y,5)
    if im is None:return
    X,Y,I=im
    ok=np.isfinite(I)&(X*X+Y*Y<22)
    if ok.sum()<43:return
    x,y,z=X[ok],Y[ok],I[ok]
    b=np.median(z)
    a=z[x*x+y*y<2.5].max(initial=b)-b
    if a<7*sigma:return
    def fun(p):
        u,v,l,A,B,C,D=p
        return (A*(1+((x-u)**2+(y-v)**2)/l**2)**-3+B+C*x+D*y-z)/sigma
    p=least_squares(fun,[0,0,2,a,b,0,0],loss='soft_l1',f_scale=2,bounds=([-1,-1,1,0,-np.inf,-np.inf,-np.inf],[1,1,3.6,np.inf,np.inf,np.inf,np.inf]),max_nfev=35).x
    u,v,l,A=p[:4]
    if A/sigma>10 and 1.34<l<2.8 and math.hypot(u,v)<.62 and scatter(fun(p))<3:
        return np.array([u,v,l,A/sigma])
def process(row):
    d,h=fits.getdata(row['path'],header=True)
    w=WCS(h)
    mjd=h['MJD_OBS']
    assert abs(float(row['mjd'])-mjd)<.001 and h['BAND']==int(row['band'])
    ra,de,t,e,n=gaia(mjd)
    pos=np.column_stack(w.world_to_pixel_values(ra,de))
    x,y=pos[0]
    if not (abs(x-96)<6 and abs(y-96)<6):return None
    sky=d[35:-35,35:-35]
    sig=scatter(sky)
    refs=[]
    for j,(u,v) in enumerate(pos[2:],2):
        q=ref(d,u,v,sig)
        if q is not None:refs.append((j,*q))
    if len(refs)<3:return None
    refs=np.array(refs)
    med=np.median(refs[:,1:3],axis=0)
    refs=refs[np.linalg.norm(refs[:,1:3]-med,axis=1)<.33]
    if len(refs)<3:return None
    dx,dy,width=np.median(refs[:,1:4],axis=0)
    # Convert angular displacements (east, north) to WISE detector pixels.
    matrix=(np.column_stack(w.world_to_pixel_values(ra[0]+np.array([1,0])/(3600*np.cos(np.deg2rad(de[0]))),de[0]+np.array([0,1])/3600))-pos[0]).T
    X,Y,I=stamp(d,x+dx,y+dy,6)
    noise=sig
    I=I-np.nanmedian(I)
    good=np.isfinite(I)&(abs(I)<9*noise)&(X*X+Y*Y<5.6**2)
    if good.sum()<72 or good[X*X+Y*Y<3].sum()<6:return None
    return dict(t=t,e=e,n=n,x=X,y=Y,z=np.where(good,I,0.),mask=good,sig=sig,width=width,mat=matrix,
        near=pos[1]-pos[0],shift=[dx,dy],nref=len(refs),zp=h['MAGZP'],band=int(row['band']),ep=row['season'],name=row['path'],refs=refs)
def run():
    Path('cache').mkdir(exist_ok=True)
    exp=list(csv.DictReader(open('exposures.csv')))
    available=[r for r in exp if Path(r['path']).exists()]
    for r in available:
        p=Path('cache')/(Path(r['path']).stem+'.npz')
        if p.exists():continue
        z=process(r)
        if z:np.savez(p,**z)
    print(len(available),'downloaded',len(list(Path('cache').glob('*.npz'))),'aligned')
    for b in (1,2):
        ds=[dict(np.load(q)) for q in sorted(Path('cache').glob(f'*-{b}.npz'))]
        if ds:print(b,'median shift x,y, width, nref, noise',np.median([[*z['shift'],z['width'],z['nref'],z['sig']] for z in ds],axis=0))
if __name__=='__main__':run()
