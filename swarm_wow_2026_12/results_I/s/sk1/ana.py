import numpy as np,sys
D=np.degrees;K=0.01720209895
GM=np.array([6023600,408523.71,328900.56,3098708,1047.3486,3497.898,22902.98,19412.24])
def oe(s,mu):
    r=s[...,:3];v=s[...,3:];R=np.linalg.norm(r,axis=-1);h=np.cross(r,v);H=np.linalg.norm(h,axis=-1)
    e=np.cross(v,h)/mu-r/R[...,None];E=np.linalg.norm(e,axis=-1);a=1/(2/R-(v**2).sum(-1)/mu)
    i=np.arccos(h[...,2]/H);Om=np.arctan2(h[...,0],-h[...,1]);n=np.stack([np.cos(Om),np.sin(Om),0*Om],-1)
    w=np.arctan2((np.cross(n,e)*h).sum(-1)/H,(n*e).sum(-1))
    f=np.arctan2((np.cross(e,r)*h).sum(-1)/H,(e*r).sum(-1))
    x=np.sqrt(np.clip((1-E)/(1+E),0,None));EA=2*np.arctan(x*np.tan(f/2));M=EA-E*np.sin(EA)
    return a,E,i,Om,w,np.where(E<1,M,np.nan)
def load(f,sg,frame='bary'):
    z=np.load(f);s=z['f' if sg>0 else 'b'];na=int(z['na']);j=5 if int(z['npl'])==8 else 1
    sun=s[:,0]; mt=K*K*(1+(1/GM).sum())
    if frame=='bary': o=oe(s[:,na:],mt);J=oe(s[:,j],mt)   # J longitude about barycentre
    else: o=oe(s[:,na:]-sun[:,None],K*K);J=oe(s[:,j]-sun,K*K*(1+1/GM[4]))
    # Jupiter mean longitude; use heliocentric always for J
    J=oe(s[:,j]-sun,K*K*(1+1/GM[4]));lj=(J[5]+J[4]+J[3])[:,None]
    return o,lj
def lib(phi,c=0,dt=5.,W=0):
    """years until unwrapped angle first leaves c+-180 (circulates); also rms/centre"""
    u=np.unwrap(phi,axis=0);u0=(phi[0]-c+np.pi)%(2*np.pi)-np.pi;u=u-u[0]+u0
    bad=(np.abs(u)>np.pi)|~np.isfinite(u)
    return np.where(bad.any(0),bad.argmax(0)*dt,len(phi)*dt),u
if __name__=='__main__':
    f,q,p=sys.argv[1],int(sys.argv[2]),int(sys.argv[3])
    for fr in ('bary','helio'):
        for m in (-3,-2,-1,0,1,2,3):
            if (p+m)%2: continue
            t=[]
            for sg in (1,-1):
                (a,e,i,Om,w,M),lj=load(f,sg,fr); phi=q*M-p*lj+p*Om+m*w   # rotationally invariant; m=-p retro k=0, m=+p prograde k=0
                for c in (0,np.pi):
                    T,u=lib(phi,c);k=max(2,int(np.median(T)/5));amp=(np.nanmax(u[:k,0])-np.nanmin(u[:k,0]))/2
                    t.append(f"{'F' if sg>0 else 'B'} c{int(round(D(c)))}: min {T.min():.0f} med {np.median(T):.0f} max {T.max():.0f} frac>1kyr {np.mean(T>1000):.2f} amp {D(amp):.0f}")
            print(fr,'m=%d'%m,' | '.join(t))
