import zipfile,pandas as pd,numpy as np
z=zipfile.ZipFile('dl/ep_W_0.bin');rng=np.random.default_rng(3);out=[]
for t,i,P,T0,h in((162583323,'5374644253706949632',.249084,4046.18484,5.5),(275414495,'1951974438885449984',.270069,2797.34831,5.5),(138440897,'1143749073667258240',.260848,1842.70868,5.5),(345449417,'3277163027281005952',.131136,1438.38694,5.5)):
    d=pd.read_csv(z.open(f'EPOCH_PHOTOMETRY_Gaia_DR4_{i}.csv'));d=d[d.g_flux.notna()];T=d.g_obs_time.values+2455197.5-2457000;y=(d.g_flux/d.g_flux.median()).values;y=np.clip(y,.9,1.02);s=1.4826*np.median(abs(y-1))
    g=np.arange(P*(1-1e-4),P*(1+1e-4),P*P*.003/4000)
    M=np.array([abs((((T-T0)/p+.5)%1-.5)*p*1440)<h for p in g]);n=np.maximum(M.sum(1),1)
    st=lambda y:np.where(M.sum(1)>1,(M@(1-y))/s/np.sqrt(n),0)
    r=st(y);j=r.argmax();nu=np.array([st(rng.permutation(y)).max() for _ in range(2000)])
    m=M[j];print(t,'best',r[j].round(2),'P %.7f'%g[j],'n_in',m.sum(),'in-window fluxes',np.sort(y[m]).round(4),'mean depth %.4f'%(1-y[m].mean()),'shuffled max',nu.max().round(2),'p=%.4f'%((nu>=r[j]).mean()),'points <1-4s:',(y<1-4*s).sum(),'of which in window',(m&(y<1-4*s)).sum())
    ph2=abs((((T-T0)/g[j])%1-.5)*g[j]*1440)<h;print('   secondary window n',ph2.sum(),'depth %.4f'%((1-y[ph2]).mean() if ph2.any() else np.nan))
