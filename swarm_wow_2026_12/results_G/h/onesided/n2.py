from vet2 import *
I=pd.read_csv('idxs.csv')
for tic,P,f0 in ((274348764,.83205,25.9979),(277565268,1.096021,9.7468),(277565268,1.096021,19.4936),(428942240,1.053097,9.4333)):
    a=b=0;mx=[]
    for fn,s in zip(I[I.tic==tic].file,I[I.tic==tic].sector):
        t,y,h=load(fetch(fn));t,r,_=clean(t,y,P);T=t[-1]-t[0];tm=t-t.mean()
        M=lambda F:np.concatenate([[np.cos(2*np.pi*x*tm),np.sin(2*np.pi*x*tm)] for x in F]).T
        pk,T,sg=peaks(t,r,P,nmax=25,snr=4.5);S=0
        fq,A=aspec(t,r-M([f0])@LS(M([f0]),r)[0],16);ks=[-3,-2,-1,1,2,3]
        pw=lambda fo:sum(A[int(round((f0+k*fo)/fq[1]))]**2 for k in ks)
        w=np.random.default_rng(s).uniform(.55,1.7,1500)/P
        for q in (1,.5,2,1.5,2/3.,4/3.): w=w[abs(w-q/P)>1.2/T]
        z=np.array([pw(x) for x in w]);v=pw(1/P);a+=np.sum(z>=v);b+=len(z);mx.append(round(v/np.median(z),1))
    print(tic,f0,'wrong>=true over all sectors %d/%d'%(a,b),'true/median per sector',mx,flush=True)
