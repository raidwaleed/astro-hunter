import numpy as np,sys
src=open('/tmp/claude-0/s/692694774942/scratchpad/deep/pdot.py').read().split("print('N',len(y)")[0].replace("for _ in range(4):","for _ in range(0):"); exec(src)
z=np.load('/tmp/claude-0/s/692694774942/scratchpad/deep/pd.npz'); f,fd=float(z['f']),float(z['fd']); 
s=np.hypot(e,.13)
for _ in range(5):
    c,r=chi(f,fd,s); j=np.sqrt(max(np.average((r*s)**2-e**2),1e-6)); s=np.hypot(e,j)
c,r=chi(f,fd,s); lin=min(chi(f+k/2741,0,s)[0] for k in np.linspace(-.6,.6,121)); print('jitter with spin-down %.3f; chi2 %.0f; best without %.0f; difference %.0f'%(j,c,lin,lin-c))
np.save('/tmp/claude-0/s/692694774942/scratchpad/deep/s.npy',s)
# residuals after orbit, fundamental only: phase per season at constant frequency
C,A=design(f,fd); M=np.vstack([C,A])/s; co,*_=np.linalg.lstsq(M.T,y/s,rcond=None); n=len(C); orb=co[:n]@C; side=co[n+2:]@A[2:]; amp=np.hypot(co[n],co[n+1]); print('pulse semi-amplitude %.3f mag; sidebands (-2,-1,+1,+2):'%amp,np.round(np.hypot(co[n+2:n+6],co[n+6:n+10]),3),'2nd harm %.3f'%np.hypot(*co[n+10:n+12]))
q=y-orb-side; fc=f
def phase(m,f,fd):
    ph=2*np.pi*(f*x[m]+.5*fd*x[m]**2); B=np.array([np.cos(ph),np.sin(ph)])/s[m]; N=np.linalg.inv(B@B.T); a=N@(B@(q[m]/s[m])); p=np.arctan2(a[1],a[0])/2/np.pi; A_=np.hypot(*a); return p,np.sqrt(N[0,0])/A_/2/np.pi,A_
yr=(d.t.values-58119)/365.25+2018; print('season  N   phase(const f)  err   phase(with spin-down)  err  amp')
for a in range(2018,2026):
    m=(yr>=a)&(yr<a+1)
    if m.sum()<30: print(a,m.sum()); continue
    p,ep,A_=phase(m,f,0); p2,e2,_=phase(m,f,fd); print(a,m.sum(),'%.3f  %.3f     %.3f  %.3f  %.2f'%(p%1,ep,p2%1,e2,A_))
# per band and per field-of-view independent spin-down
def fitone(m):
    best=(9e9,)
    for df in np.linspace(-.5,.5,41):
        for dd in np.linspace(-8,4,61):
            ph=2*np.pi*((f+df/2741)*x[m]+.5*dd/2741**2*x[m]**2); B=np.array([np.cos(ph),np.sin(ph),np.ones(m.sum())])/s[m]; Q,_=np.linalg.qr(B.T); Y=q[m]/s[m]; rr=Y-Q@(Q.T@Y); v=rr@rr
            if v<best[0]: best=(v,df,dd)
    return best
def lin1(m): 
    return min(((lambda Y,Q:((Y-Q@(Q.T@Y))**2).sum())(q[m]/s[m],np.linalg.qr((np.array([np.cos(2*np.pi*(f+df/2741)*x[m]),np.sin(2*np.pi*(f+df/2741)*x[m]),np.ones(m.sum())])/s[m]).T)[0])) for df in np.linspace(-.8,.8,81))
for nm,m in [(c,d.filtercode.values=='z'+c) for c in 'gri']+[('ccd/field '+str(k),d.oid.values==k) for k in d.oid.value_counts().index[:4]]:
    b=fitone(m); print(nm,m.sum(),'nudot %.2e'%(b[2]/2741**2/86400**2),'gain over constant %.0f'%(lin1(m)-b[0]))
