# per-sector mid-eclipse times -> linear ephemeris with error -> Gaia DR4 test only inside +-4 sigma of the TESS period
import zipfile,pandas as pd,numpy as np,vet
z=zipfile.ZipFile('dl/ep_W_0.bin');rng=np.random.default_rng(5)
for t,i,P,T0,hw in((275414495,'1951974438885449984',.270069,2797.34831,5.),(138440897,'1143749073667258240',.260848,1842.70868,6.),(162583323,'5374644253706949632',.249084,4046.18484,6.)):
    X=[];Y=[];E=[]
    for o in vet.fetch(t,9):
        T=o['t'];y=o['p']/np.median(o['p']);
        for u in np.unique(np.floor(T)):g=np.floor(T)==u;y[g]/=np.median(y[g])
        s=1.4826*np.median(abs(y-1));g=(y<1+5*s)&(y>1-12*s);T,y=T[g],y[g]
        half=T<np.median(T)
        for H in((half,~half) if len(np.unique(np.floor(T)))>12 else (half|True,)):
            tt,yy=T[H],y[H];n0=np.round((np.median(tt)-T0)/P);gr=np.arange(-40,40,.25)/1440
            # local: phase-fold with trial P, scan centre
            sc=[]
            for d in gr:
                M=((tt-T0-d)/P+.5)%1-.5;M=abs(M*P*1440);a=M<hw;b=(M>14)&(M<30);sc.append((yy[b].mean()-yy[a].mean())/(s/np.sqrt(a.sum())))
            sc=np.array(sc);j=sc.argmax();ok=sc>sc[j]-.5*0-1/ (2*sc[j])
            # error from chi2 drop of 1
            c2=sc[j]**2-sc**2;w=gr[c2<1];X.append(n0);Y.append(T0+n0*P+gr[j]);E.append(max(.5/1440,(w.max()-w.min())/2) if len(w)>1 else .5/1440)
    X,Y,E=map(np.array,(X,Y,E));A=np.column_stack([np.ones(len(X)),X-X[0]])/E[:,None];C=np.linalg.inv(A.T@A);c=C@A.T@(Y/E);res=(Y-c[0]-c[1]*(X-X[0]))*1440
    sc=max(1,np.sqrt((res**2/(E*1440)**2).sum()/max(1,len(X)-2)));sP=np.sqrt(C[1,1])*sc
    print(t,'P=%.7f +- %.7f T0=%.5f'%(c[1],sP,c[0]),'O-C min',res.round(1),'err',(E*1440).round(1))
    P1,T1=c[1],c[0]
    d=pd.read_csv(z.open(f'EPOCH_PHOTOMETRY_Gaia_DR4_{i}.csv'));d=d[d.g_flux.notna()];T=d.g_obs_time.values+2455197.5-2457000;y=np.clip((d.g_flux/d.g_flux.median()).values,.9,1.02);s=1.4826*np.median(abs(y-1))
    R=4*sP;g=np.linspace(P1-R,P1+R,int(max(5,2*R/(P*P*.003/4000))))
    M=np.array([abs((((T-T1)/p+.5)%1-.5)*p*1440)<hw for p in g]);n=M.sum(1);st=lambda y:np.where(n>1,(M@(1-y))/s/np.sqrt(np.maximum(n,1)),0)
    r=st(y);j=r.argmax();nu=np.array([st(rng.permutation(y)).max() for _ in range(20000)])
    print('   Gaia: trials',len(g),'best',r[j].round(2),'P %.7f'%g[j],'n_in',n[j],np.sort(y[M[j]]).round(4),'p(shuffle)=%.5f'%((nu>=r[j]-1e-9).mean()))
