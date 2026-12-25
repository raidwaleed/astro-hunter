import sys; from classify import *
# for each clone: window round today with lam-lamP librating inside (lo,hi) unwrapped; prints fractions
n_,P,dt=sys.argv[1],PL[sys.argv[2]],float(sys.argv[3]); X=np.load('cl_'+n_.replace(' ','_')+'.npy'); n=len(X)//2; c,M=bary(X); a,e,i,O,w,Ma=elems(X,c[:,None],M); L=O+w+Ma
T=[]
for j in range(5,X.shape[1]):
    u=np.unwrap(L[:,j]-L[:,P]); u=np.degrees(u); u=u-360*np.round(u[n]/360)
    b=n
    while b>0 and -178<u[b]<178: b-=1
    f=n
    while f<2*n and -178<u[f]<178: f+=1
    T.append(((n-b)*dt,(f-n)*dt,u[b:f].min(),u[b:f].max(),u[b+1:f].mean()))
T=np.array(T); print(n_,'stays within +-178 of planet (QS/compound): back yr pct',np.percentile(T[:,0],[5,50,95]),'fwd',np.percentile(T[:,1],[5,50,95]),'min/max phi med',np.median(T[:,2]).round(),np.median(T[:,3]).round(),'mean',np.median(T[:,4]).round(), 'nominal',T[0].round())
