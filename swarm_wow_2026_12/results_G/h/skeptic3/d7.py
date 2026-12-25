exec(open('d3.py').read().split("off=np.arange")[0])
from scipy.special import erf
off=np.arange(.2,3.77,.06); res=[]
nulls=[]
for R0 in (1.6,2.1):
  res=[]; NN=[]
  for s in (4,5,6,31,32,33,67,87,94,98):
    t,F,x,y,h=load(f'cut/D_{s}.fits',RA,DE)
    f,bg,*_=phot(F,x,y); g=bg<np.quantile(bg,.93); t,F=t[g],F[g]
    ny,nx=F.shape[1:]; b=np.hypot(*(np.mgrid[:ny,:nx]-np.array([y,x])[:,None,None]))>4.2; F=F-np.median(F[:,b],axis=1)[:,None,None]
    w=WCS(h[2].header); q0=lambda e,n:np.array(w.all_world2pix(RA+e/3600/np.cos(np.radians(DE)),DE+n/3600,0),float)
    im=np.median(F,0); Y,X=np.mgrid[:ny,:nx]; p12=q0(-41.6,22.7)-q0(0,0)
    def psf(x0,y0,sg,sy): 
        q=lambda c,z,sg:.5*(erf((c+.5-z)/sg/2**.5)-erf((c-.5-z)/sg/2**.5)); return q(X,x0,sg)*q(Y,y0,sy)
    near=np.hypot(X-x,Y-y)<3.2
    fn=lambda p:p[4]*psf(p[0],p[1],p[2],p[3]); 
    r=least_squares(lambda p:(fn(p)+p[5]*psf(p[0]+p12[0],p[1]+p12[1],p[2],p[3])-im)[near],[x,y,.7,.7,im.max()*2.5,im.max()*2.5]).x
    I0=im-r[5]*psf(r[0]+p12[0],r[1]+p12[1],r[2],r[3])   # empirical A image
    gx=(fn([r[0]+.05,*r[1:]])-fn([r[0]-.05,*r[1:]]))/.1; gy=(fn([r[0],r[1]+.05,*r[2:]])-fn([r[0],r[1]-.05,*r[2:]]))/.1
    m=np.hypot(X-r[0],Y-r[1])<R0; D=defimg(t,F,0).mean(0); N=np.array([defimg(t,F,o).mean(0) for o in off]); sd=N.std(0)[m]
    M=np.c_[I0[m],gx[m],gy[m]]/sd[:,None]; J=np.array([(q0(1,0)-q0(0,0)),(q0(0,1)-q0(0,0))]).T; Ji=np.linalg.inv(J)
    sol=lambda I:np.linalg.lstsq(M,I[m]/sd,rcond=None)[0]
    a=sol(D); # linear terms: amp, amp*dx, amp*dy -> store; combine amp-weighted
    sk=Ji@a[1:]; n_=np.array([[q[0],*(Ji@q[1:])] for q in map(sol,N)]); res.append([a[0],*sk]); NN.append(n_)
  res=np.array(res); A0=.0008
  # combined offset = sum w*(amp*off)/sum(w*amp)
  sg=np.array([[n[:,j].std() for j in (1,2)] for n in NN]); wt=1/sg**2
  comb=lambda R:np.array([(wt[:,j]*R[:,j+1]).sum()/(wt[:,j]*A0).sum() for j in (0,1)])
  rng=np.random.default_rng(0); sim=np.array([comb(np.array([n[rng.integers(len(n))] for n in NN])) for _ in range(4000)])
  o=comb(res); C=np.linalg.inv(np.cov(sim.T))
  jk=np.array([(wt[k,:]*res[k,1:]).sum(0)/(wt[k,:].sum(0)*A0) for k in [np.arange(len(res))!=i for i in range(len(res))]])
  print('R',R0,'offset E,N = %.2f+-%.2f, %.2f+-%.2f arcsec'%(o[0],sim[:,0].std(),o[1],sim[:,1].std()),'jackknife err',np.round(jk.std(0)*np.sqrt(len(res)-1),2))
  for k,p in {'A':(0,0),'B(0.86")':(-.82,.25),'G16.9':(4.5,-.7),'C':(-10.1,-7.8)}.items(): d=o-np.array(p); print('   ',k,'chi2(2dof) %.1f'%(d@C@d))
  print('   per sector E',np.round(res[:,1]/A0,1),'N',np.round(res[:,2]/A0,1))
