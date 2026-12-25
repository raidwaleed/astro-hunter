import numpy as np,pandas as pd,sys,ast
from scipy.optimize import least_squares
MU=2.9591220828559115e-4
def kep(s0,t):
    """universal-ish: two-body via elements, vectorised. s0=(6), t days from epoch -> pos(n,3)"""
    r0=s0[:3];v0=s0[3:];R=np.linalg.norm(r0);al=2/R-v0@v0/MU;a=1/al;n=np.sqrt(MU/a**3)
    ec=1-R/a;es=r0@v0/np.sqrt(MU*a);M=n*t;E=M+0.
    for _ in range(12): E-=(E-ec*np.sin(E)+es*(1-np.cos(E))-M)/(1-ec*np.cos(E)+es*np.sin(E))
    f=1-a/R*(1-np.cos(E));g=t+(np.sin(E)-E)/n
    return f[:,None]*r0+g[:,None]*v0
def build(num,d,sel):
    s=sel[sel.number_mp==num].iloc[0]; x=s.h_state_vector; x=np.array(ast.literal_eval(x) if isinstance(x,str) else x,float)
    q=d[(d.number_mp==num)&d.al_orbit_residual.notna()&(d.obs_rejected_by_fit.astype(str).str.lower()!='true')].copy()
    g=q.groupby('transit_id'); 
    T=g.agg(t=('epoch','mean'),y=('al_orbit_residual','mean'),n=('epoch','size'),sd=('al_orbit_residual','std'),pa=('position_angle_scan','mean'),fov=('fov','first'),ph=('phase_angle','mean'),g=('g_mag','first'),ra=('ra','mean'),dec=('dec','mean'),xg=('x_gaia','mean'),yg=('y_gaia','mean'),zg=('z_gaia','mean'),rs=('ra_error_systematic','mean'),ds=('dec_error_systematic','mean'),rr=('ra_error_random','median')).reset_index().sort_values('t').reset_index(drop=True)
    # equatorial state?  choose frame by comparing direction with ra,dec
    ra,de,pa=np.radians(T.ra.values),np.radians(T.dec.values),np.radians(T.pa.values)
    u=np.c_[np.cos(de)*np.cos(ra),np.cos(de)*np.sin(ra),np.sin(de)]; e=np.c_[-np.sin(ra),np.cos(ra),0*ra]; nn=np.c_[-np.sin(de)*np.cos(ra),-np.sin(de)*np.sin(ra),np.cos(de)]
    al=e*np.sin(pa)[:,None]+nn*np.cos(pa)[:,None]
    G=T[['xg','yg','zg']].values; dt=T.t.values-s.epoch_state_vector
    def pos(x): 
        p=kep(x,dt); D=np.linalg.norm(p-G,axis=1); return kep(x,dt-D/173.1446)
    p=pos(x)-G; D=np.linalg.norm(p,axis=1); sep=np.degrees(np.arccos(np.clip((p*u).sum(1)/D,-1,1)))
    K=np.zeros((len(T),6))
    for k in range(6):
        h=1e-6 if k<3 else 1e-8; y=x.copy();y[k]+=h; z=x.copy(); z[k]-=h
        K[:,k]=(((pos(y)-pos(z))*al).sum(1)/D)
    K/=np.linalg.norm(K,axis=0)
    sun=-pos(x); sun/=np.linalg.norm(sun,axis=1)[:,None]
    T['D']=D; T['kpm']=D*149597870.7/206264806.247; T['tl']=T.t-D/173.1446
    T['se']=np.sqrt((T.sd.fillna(T.sd.median()).clip(lower=T.sd.median()*.5)**2/T.n.clip(lower=1)))
    T['win']=(T.t.diff()>5).cumsum()
    return T,K,al,(sun*al).sum(1),sep.max()
class M:
    def __init__(s,T,K,al,sun,floor=0.3,extra=False):
        s.T=T;s.w=1/np.sqrt(T.se.values**2+floor**2);s.kpm=T.kpm.values;s.al=al
        B=[K]
        if extra: B.append((sun/s.kpm)[:,None])
        s.B=np.hstack(B)*s.w[:,None]; s.B/=np.linalg.norm(s.B,axis=0); Q,_=np.linalg.qr(s.B); s.Q=Q; s.y=s.p(T.y.values*s.w); s.c0=s.y@s.y
    def p(s,v): return v-s.Q@(s.Q.T@v)
    def gen(s,P,y=None):
        """6 linear params (any centred ellipse)"""
        y=s.y if y is None else y; ph=2*np.pi*s.T.tl.values/P
        A=s.al*(s.w/s.kpm)[:,None]; X=np.hstack([A*np.cos(ph)[:,None],A*np.sin(ph)[:,None]]); X=s.p(X)
        c,*_=np.linalg.lstsq(X,y,rcond=1e-6); r=y-X@c; return r@r,c
    def poles(s,m=120):
        i=np.arange(m)+.5; z=1-i/m; f=np.pi*(1+5**.5)*i  # half sphere, both senses covered by free phase sign? handled below
        return np.c_[np.sqrt(1-z*z)*np.cos(f),np.sqrt(1-z*z)*np.sin(f),z]
    def basis(s,p):
        a=np.cross(p,[0,0,1.]) if abs(p[2])<.9 else np.cross(p,[1.,0,0]); a/=np.linalg.norm(a); return a,np.cross(p,a)
    def circX(s,P,p):
        a,b=s.basis(p); ph=2*np.pi*s.T.tl.values/P; c,q=np.cos(ph),np.sin(ph); u=s.al@a*s.w/s.kpm;v=s.al@b*s.w/s.kpm
        return s.p(np.c_[u*c+v*q,-u*q+v*c])
    def circ(s,P,p,y=None):
        y=s.y if y is None else y; X=s.circX(P,p); c,*_=np.linalg.lstsq(X,y,rcond=None); r=y-X@c; return r@r,c
def prepgrid(m,fs,npole=150):
    """orthonormal bases for circular fits: Q arrays [nf,npole*2 senses,n,2]"""
    ps=m.poles(npole); ps=np.vstack([ps,-ps]); ph=2*np.pi*m.T.tl.values
    ab=[m.basis(p) for p in ps]; W=(m.w/m.kpm); U=np.array([m.al@a*W for a,b in ab]);V=np.array([m.al@b*W for a,b in ab])
    return ps,U,V,ph
def scanc(m,fs,g,Y):
    """min chi2 over poles for each f, for many data vectors Y (n,ny). circular."""
    ps,U,V,ph=g; out=np.empty((len(fs),Y.shape[1])); arg=np.empty((len(fs),Y.shape[1]),int); Y0=(Y**2).sum(0); Q=m.Q
    for i,f in enumerate(fs):
        c,q=np.cos(ph*f),np.sin(ph*f); X1=U*c+V*q; X2=-U*q+V*c
        X1=X1-(X1@Q)@Q.T; X2=X2-(X2@Q)@Q.T
        a=(X1*X1).sum(1);b=(X2*X2).sum(1);d=(X1*X2).sum(1);y1=X1@Y;y2=X2@Y; det=(a*b-d*d)[:,None]
        R=(b[:,None]*y1**2+a[:,None]*y2**2-2*d[:,None]*y1*y2)/det
        arg[i]=R.argmax(0); out[i]=Y0-R.max(0)
    return out,arg
