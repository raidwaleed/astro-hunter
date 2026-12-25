import sys; from unw import *
def ev(name,res,dt,kfix=0):
    tag,pq=res.split(); p,q=map(int,pq.split('/-')); X=np.load('cl_'+name.replace(' ','_').replace('/','-')+'.npy'); nn=len(X)//2; cb,Mb=bary(X); H=elems(X,X[:,[0]],MSUN); B=elems(X,cb[:,None],Mb)
    ra=np.median(B[0][nn-20:nn+20,5]); R=[]
    for j in range(5,X.shape[1]):
        ph=angles(X,j,ra,PL[tag],p,q,H,B)[kfix]; ph=np.where(np.isfinite(ph),ph,2.*np.arange(len(ph))); l,r=nowin(ph,nn,np.radians(330)); z=np.exp(1j*ph[l:r+1]).mean()
        R.append(((nn-l)*dt/1e3,(r-nn)*dt/1e3,cycles(ph,l,r)/2,abs(z),np.degrees(np.angle(z))))
    R=np.array(R); f=lambda c:np.percentile(R[:,c],[5,50,95]).round(2)
    print(name,res,'k',kfix,'N',len(R),'back',f(0),'fwd',f(1),'cycles',f(2),'R',f(3),'cen',f(4),'| frac with >=5 cycles',np.mean(R[:,2]>=5).round(2),'now(>=1kyr both sides)',np.mean((R[:,0]>=1)&(R[:,1]>=1)).round(2),'nominal',R[0].round(2))
if __name__=='__main__':
    for a in sys.argv[2:]:
        n,r,k=a.split(':'); 
        try: ev(n,r,float(sys.argv[1]),int(k))
        except FileNotFoundError: print('nofile',n)
