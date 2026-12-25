import sys; from wob import *
# diagnostics for one object
def load(n):
    a=(n-1)//700*700+1; p=f'{H}/dl/tr_{a:06d}.parquet'
    d=pd.read_parquet(p,filters=[('source_id','==',-4284967296+10*n)]); return prep(d,n),d
def diag(n,P0=None,nb=60):
    o,d=load(n); N=len(o['t']); f,c,c0=scan(o); b=best(f,c,c0,N); print('\n==',SB.full_name[n],'D',SB.diameter[n],'H',SB.H[n],'rot',SB.rot_per[n],'N',N); print(' best P %.5f lp %.2f R %.3f 2nd P %.5f %.2f'%b)
    w=windows(o['t']); rng=np.random.default_rng(1)
    nl=[]
    for k in range(nb):
        off=rng.uniform(-60,60,w[-1]+1)[w]; f2,c2,c02=scan(o,t=o['t']+off); nl.append(best(f2,c2,c02,N)[1])
    nl=np.array(nl); print(' window-scramble null: %d/%d as good; null median %.1f min %.1f'%((nl<=b[1]).sum(),nb,np.median(nl),nl.min()))
    idx=[]; fc=c.copy()
    for k in range(6):
        i=int(np.argmin(fc)); idx.append((round(1/f[i],4),round(float(logp(c[i],c0,N)),1))); fc[np.abs(f-f[i])<0.004]=1e300
    print(' peaks',idx)
    # split halves: best period in each half and power at full-period
    for nm,m in (('half1',np.arange(N)<N//2),('half2',np.arange(N)>=N//2),('fov-even',np.arange(N)%2==0),('fov-odd',np.arange(N)%2==1)):
        q={k:np.ascontiguousarray(v[m]) for k,v in o.items()}
        f1,c1,c01=scan(q,w=np.unique(w[m],return_inverse=True)[1]); bb=best(f1,c1,c01,m.sum()); near=np.abs(f1-1/b[0])<1.5/np.ptp(q['t']); 
        r=float(logp(c1[near].min(),c01,m.sum())); print('  ',nm,m.sum(),'best P %.4f lp %.1f; at P: lp %.1f'%(bb[0],bb[1],r),'rank frac %.4f'%((c1<c1[near].min()).mean()))
    p,C,mod=fitP(o,b[0]); A,B=p[:3],p[3:6]; n_=np.cross(A,B); e=np.sqrt(np.diag(C)); r=(o['y']-mod)/o['sig']
    print('  A',A.round(2),'B',B.round(2),'err',e[:6].round(2),'|A|,|B|,cos %.2f %.2f %.2f'%(np.linalg.norm(A),np.linalg.norm(B),A@B/np.linalg.norm(A)/np.linalg.norm(B)),'phase term %.2f+-%.2f km'%(p[6],e[6]),'rchi before %.2f after %.2f'%(np.sqrt(np.sum((o['y']/o['sig'])**2)/N),np.sqrt((r**2).sum()/(N-7))),'med sig mas %.2f km/mas %.2f'%(np.median(o['sm']),np.median(o['k'])))
    return o,d,b
if __name__=='__main__':
    for n in sys.argv[1:]: diag(int(n))
