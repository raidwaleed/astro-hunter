from mpc import *
d=load(161553); d,w,A,y,sg=fitclip(d); n=len(d); t=d.t.values-d.t.mean(); T=np.ptp(t); print(n,T)
def ex(f,s):
    ph=2*np.pi*f*t-2*s*d.lam.values; X=np.c_[A,np.cos(ph),np.sin(ph)]*np.sqrt(w)[:,None]; c,*_=np.linalg.lstsq(X,y*np.sqrt(w),rcond=None); r=y*np.sqrt(w)-X@c; return n/2*np.log10((r@r)/(w*y*y).sum())
F=np.arange(21.9422,21.9444,2e-5); e=[ex(f,-1) for f in F]; i=np.argmin(e); print('exact',F[i],e[i])
for ov in (3,4,8):
  for hw in (.003,4):
    ff,M=scan(d,w,A,y,21.94325-hw,21.94325+hw,ov); k=M[1].argmax(); print(ov,hw,ff[k],n/2*np.log10(1-M[1][k]),ff[1]-ff[0],len(ff))
