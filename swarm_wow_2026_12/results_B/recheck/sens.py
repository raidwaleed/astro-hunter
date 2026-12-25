import numpy as np,coadd as c
h=np.load('hyper_SPEC.csv.npz'); r=np.random.default_rng(5); vs=np.arange(-1000,1001,40.); W=h['W']
# real noise of the target: residual of its coadd about a smooth curve, added as a random circular shift so correlations are kept
ok=(W>846.8)&(W<869.6); x=(W-858)/12; P=np.vander(x,5); s=np.linalg.lstsq(P[ok]/h['e'][ok,None],h['f'][ok]/h['e'][ok],rcond=None)[0]; res=(h['f']-P@s)[ok]
for f in ('ctrl_2922292350887691264.zip.npz','ctrl_5610429024727430144.zip.npz'):
    d=np.load(f); out=[];D=[]
    for sh in (0,200,350,500):
        for _ in range(12):
            q=np.ones(len(W)); g=np.interp(W*(1-sh/c.C),d['W'],d['f']); g[ok]=g[ok]+np.roll(res,r.integers(1,len(res)))*(1 if r.random()<.5 else -1)
            b,q0,_=c.fit(W,g,h['e'],vs); out.append(vs[b.argmin()]-sh); D.append(q0-b.min())
    out=np.array(out); print(f[5:24],'median offset',np.median(out),'within 150 km/s: %d of %d'%((np.abs(out-np.median(out))<150).sum(),len(out)),'dchi2 median',np.median(D).round(0),'min',np.min(D).round(0),flush=True)
