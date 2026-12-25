import zipfile,io,pandas as pd,numpy as np
b=pd.read_pickle('sample.pkl').set_index('TICID')
E={162583323:(.249084,4046.18484),275414495:(.270069,2797.34831),138440897:(.260848,1842.70868),345449417:(.131136,1438.38694),339688931:(.47822,None),111494999:(.44605,None),91035708:(.46309,None)}
for f in('dl/ep_W_0.bin','dl/ep_A_0.bin'):
    z=zipfile.ZipFile(f)
    for n in z.namelist():
        i=n.split('_')[-1][:-4]
        t=b.index[b.GaiaEDR3==i][0];d=pd.read_csv(z.open(n));d=d[d.g_flux.notna()]
        T=d.g_obs_time.values;y=(d.g_flux/d.g_flux.median()).values;s=1.4826*np.median(abs(y-1))
        lo=[(round(a,3),round(c,3)) for a,c in zip(T,y) if c<1-4*s]
        print(t,i,'N',len(T),'t',T.min().round(1),T.max().round(1),'mad %.4f'%s,'medianerr %.4f'%np.median(d.g_flux_error/d.g_flux),'low pts',lo[:10])
        if t in E and E[t][1]:
            P,T0=E[t];tb=T+2455197.5-2457000
            # search small period range (sigma from TESS), depth in window vs flipped
            g=np.arange(P*(1-1e-4),P*(1+1e-4),P*P*.0015/4000);r=[]
            for p in g:
                m=abs((((tb-T0)/p+.5)%1-.5)*p*1440)<5.5;r.append(((1-y[m]).sum()/s/np.sqrt(m.sum())) if m.sum()>1 else 0)
            r=np.array(r);print('   best',r.max().round(2),'at',g[r.argmax()].round(7),'flipped',(-r.min()).round(2),'n',len(g))
        elif t in E:
            P=E[t][0];best=None
            for p in np.arange(P*(1-2e-3),P*(1+2e-3),P*P*.003/2000):
                ph=(T/p)%1;o=np.argsort(ph);q=y[o];v=np.abs(np.diff(np.r_[q,q[0]])).sum()
                if best is None or v<best[0]:best=(v,p)
            print('   string-length best P %.6f, unphased %.2f vs %.2f'%(best[1],best[0],np.abs(np.diff(np.random.permutation(y))).sum()),'min flux',y.min().round(3))
