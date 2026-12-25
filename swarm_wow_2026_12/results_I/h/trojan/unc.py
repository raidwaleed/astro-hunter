import sys; from unw import *
from clones import cov
def ev(name,res,dt):
    tag,pq=res.split(); p,q=pq.split('/-'); X=np.load('cl_'+name.replace(' ','_')+'.npy'); nn=len(X)//2; cb,Mb=bary(X); H=elems(X,X[:,[0]],MSUN); B=elems(X,cb[:,None],Mb)
    ra=np.median(B[0][nn-20:nn+20,5]); R=[]; 
    for j in range(5,X.shape[1]):
        best=None
        for k,ph in enumerate(angles(X,j,ra,PL[tag],int(p),int(q),H,B)):
            ph=np.where(np.isfinite(ph),ph,2.*np.arange(len(ph))); l,r=nowin(ph,nn,np.radians(345)); z=np.exp(1j*ph[l:r+1]).mean(); x=((nn-l)*dt/1e3,(r-nn)*dt/1e3,k,abs(z),np.degrees(np.angle(z))%360,np.degrees(np.ptp(np.unwrap(ph[l:r+1]))))
            if best is None or x[0]+x[1]>best[0]+best[1]: best=x
        R.append(best)
    R=np.array(R); tot=R[:,0]+R[:,1]; print(name,res,'N',len(R),'tot kyr pct 5/50/95',np.percentile(tot,[5,50,95]).round(1),'full',np.mean(tot>=2*nn*dt/1e3-.6).round(2),'back med',np.median(R[:,0]),'fwd med',np.median(R[:,1]),'k',np.bincount(R[:,2].astype(int)),'R med',np.median(R[:,3]).round(2),'cen',np.median(R[:,4]).round(),'range',np.median(R[:,5]).round(),'nominal',R[0].round(2))
if __name__=='__main__':
    for a in sys.argv[2:]: n,r=a.split(':'); ev(n,r,float(sys.argv[1]))
