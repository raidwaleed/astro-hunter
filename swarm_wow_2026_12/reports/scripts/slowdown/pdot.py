import numpy as np,pandas as pd,sys
d=pd.read_csv('/tmp/claude-0/s/692694774942/scratchpad/rep/out/ztf.csv'); 
t=d.t.values; T0=np.round(np.average(t),0); x=t-T0; Po=0.15559795347; f0=353.7829875946
fl=10**(-.4*(d.mag.values-np.median(d.mag))); 
def design(f,fd,side=True,use=slice(None)):
    X=x[use]; b=d.filtercode.values[use]; C=[]
    for c in 'gri':
        m=(b=='z'+c).astype(float); C+= [m]
        for h in (1,2,3): C+=[m*np.cos(2*np.pi*h*X/Po),m*np.sin(2*np.pi*h*X/Po)]
    ph=2*np.pi*(f*X+.5*fd*X*X); po=2*np.pi*X/Po
    A=[np.cos(ph),np.sin(ph)]
    if side: A+=[np.cos(ph+k*po) for k in(-2,-1,1,2)]+[np.sin(ph+k*po) for k in(-2,-1,1,2)]+[np.cos(2*ph),np.sin(2*ph)]
    return np.array(C),np.array(A)
y=d.mag.values; e=np.hypot(d.magerr.values,.0)
def chi(f,fd,s,side=True,use=slice(None)):
    C,A=design(f,fd,side,use); M=np.vstack([C,A])/s; Y=y[use]/s
    q,_=np.linalg.qr(M.T); r=Y-q@(q.T@Y); return (r@r),r
s=np.hypot(e,.05)
c,r=chi(f0,0,s); 
for _ in range(4):
    j=np.sqrt(max(np.average((r*s)**2-e**2),1e-6)); s=np.hypot(e,j); c,r=chi(f0,0,s)
print('N',len(y),'extra scatter',round(j,3),'chi2',round(c),'no pulse chi2',end=' ')
C,_=design(f0,0); M=C/s; q,_=np.linalg.qr(M.T); Y=y/s; rr=Y-q@(q.T@Y); print(round(rr@rr))
# grid in f and fdot (cycles/day, cycles/day^2)
span=np.ptp(x); print('span d',round(span)); best=None
F=f0+np.linspace(-6,6,121)/span; D=np.linspace(-60,60,241)/span**2
G=np.array([[chi(f,fd,s)[0] for fd in D] for f in F]); i,k=np.unravel_index(G.argmin(),G.shape); print('coarse min',G.min(),'df*span',(F[i]-f0)*span,'fd*span^2',D[k]*span**2)
srt=np.sort(G.ravel()); 
F2=F[i]+np.linspace(-.12,.12,49)/span; D2=D[k]+np.linspace(-1.2,1.2,61)/span**2
H=np.array([[chi(f,fd,s)[0] for fd in D2] for f in F2]); a,b=np.unravel_index(H.argmin(),H.shape)
prof=H.min(0); ok=prof<H.min()+1; g=D2[ok]; fd=D2[b]; efd=(g.max()-g.min())/2
sec=86400.; nud=fd/sec**2; end=efd/sec**2; P=sec/F2[a]
print('f',F2[a],'P',P,'nudot %.3e +- %.1e Hz/s'%(nud,end),'Pdot %.3e +- %.1e'%(-nud*(P**2),end*P*P),'dchi2 vs fd=0:',round(min(chi(f,0,s)[0] for f in F0) - H.min(),2) if (F0:=np.linspace(-.6,.6,241)/span+F2[a]) is not None else '')
print('AR Sco nudot about -4.6e-17..-5e-17; its effect here in cycles over half-span: ',.5*5e-17*(span/2*sec)**2)
# next minima elsewhere on the grid (aliases)
m=np.ones_like(G,bool)
for ii in range(len(F)):
    for kk in range(len(D)):
        if abs(F[ii]-F2[a])*span<.8 and abs(D[kk]-fd)*span**2<8: m[ii,kk]=False
ii,kk=np.unravel_index(np.where(m,G,9e9).argmin(),G.shape); print('next minimum chi2',G[ii,kk],'at',(F[ii]-f0)*span,D[kk]*span**2)
np.savez('/tmp/claude-0/s/692694774942/scratchpad/deep/pd.npz',s=s,f=F2[a],fd=fd,T0=T0)
