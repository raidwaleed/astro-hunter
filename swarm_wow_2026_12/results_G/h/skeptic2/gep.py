from t import *
import zipfile
ids={1951974438885449984:('B',.2700685,2852.17222,323.96681,37.23934),1143749073667258240:('C',.2608474,2602.81952,93.88867,83.01952),5374644253706949632:('D',.2490753,4075.07934,170.13362,-46.97504)}
b=epoch(list(ids),'EPOCH_PHOTOMETRY'); print(len(b),b[:2])
Z={}
if b[:2]==b'PK':
    z=zipfile.ZipFile(io.BytesIO(b)); 
    for n in z.namelist(): d=pd.read_csv(z.open(n)); Z[n]=d; print(n,d.shape)
    D=pd.concat(Z.values())
else: D=pd.read_csv(io.BytesIO(b))
print(list(D.columns)[:30])
D.to_pickle('gep.pkl')
tcol='g_obs_time'
rng=np.random.default_rng(1)
for s,(nm,P0,T0,ra,de) in ids.items():
    d=D[D.source_id==s]; d=d[d.g_flux.notna()&d.g_flux.gt(0)]; T=d.g_obs_time.values+2455197.5-2457000; y=d.g_flux.values/np.median(d.g_flux.values); e=np.maximum(d.g_flux_error.values/np.median(d.g_flux.values),0); s_=1.48*np.median(abs(y-1)); e=np.hypot(e,.6*s_)
    k=(y<1+5*s_)&(y>.9); T,y,e=T[k],y[k],e[k]
    span=abs(T-T0).max()/P0; dP={'B':2e-7,'C':1.5e-7,'D':5e-6}[nm]; g=np.arange(P0-3*dP,P0+3*dP+1e-12,.0008/span)
    def stat(y): 
        r=[]
        for p in g:
            x=(((T-T0)/p+.5)%1-.5)*p*1440; m=abs(x)<5; r.append((np.sum((1-y[m])/e[m]**2)/np.sqrt(np.sum(1/e[m]**2))) if m.sum()>1 else 0)
        return np.array(r)
    r=stat(y);i=r.argmax();p=g[i]; x=(((T-T0)/p+.5)%1-.5)*p*1440; m=abs(x)<5; xs=(((T-T0)/p)%1-.5)*p*1440; ms=abs(xs)<5
    nul=np.array([stat(rng.permutation(y)).max() for _ in range(400)])
    print(nm,'N',len(T),'sd %.4f'%s_,'trials',len(g),'best',round(r[i],1),'P %.7f'%p,'in-ecl',list(zip(x[m].round(1),(1-y[m]).round(4))),'sec',list(zip(xs[ms].round(1),(1-y[ms]).round(4))),'shuffle p',np.mean(nul>=r[i]),'null max',nul.max().round(1))
    o=~m&~ms; ph=2*np.pi*(T-T0)/p; M=np.c_[np.ones(len(T)),np.cos(ph),np.sin(ph),np.cos(2*ph),np.sin(2*ph)]; W=1/e; c=np.linalg.lstsq((M*W[:,None])[o],(y*W)[o],rcond=None)[0]; er=np.sqrt(np.diag(np.linalg.inv((M*W[:,None])[o].T@(M*W[:,None])[o]))); print('   Gaia ppt cos1 sin1 cos2 sin2',(c[1:]*1e3).round(2),'+-',(er[1:]*1e3).round(2))
