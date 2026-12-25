import sys,numpy as np
exec(open('fold.py').read().split('def depth')[0])
fo=1/1.0960185
for p,cr,t,f in load(277565268):
    raw=f; b=np.floor(t*1440/6);u,i=np.unique(b,return_inverse=True);n=np.bincount(i);t=np.bincount(i,t)/n;f=np.bincount(i,raw)/n
    for it in range(4):   # orbital harmonics k=1..30 plus slow terms, clipped
        T=t-t.mean();A=np.c_[np.ones_like(t),T,T**2,*[g(2*np.pi*k*fo*T) for k in range(1,31) for g in(np.cos,np.sin)]]
        r=f-A@np.linalg.lstsq(A,f,rcond=None)[0];g=abs(r)<5*1.48*np.median(abs(r));t,f=t[g],f[g]
    T=t-t.mean();r=r[g]*1e3;fr=np.arange(5,45,.004);X=np.array([abs(np.sum(r*np.exp(-2j*np.pi*q*T)))*2/len(T) for q in fr])
    pk=[];res=r.copy()
    for k in range(16):
        X=np.array([0]);
        X=np.abs(np.exp(-2j*np.pi*np.outer(fr[::3],T))@res)*2/len(T);q=fr[::3][X.argmax()];fine=q+np.linspace(-.012,.012,49);Y=np.abs(np.exp(-2j*np.pi*np.outer(fine,T))@res)*2/len(T);q=fine[Y.argmax()];pk.append((q,Y.max()))
        A=np.c_[*[z for w,_ in pk for z in(np.cos(2*np.pi*w*T),np.sin(2*np.pi*w*T))]];c=np.linalg.lstsq(A,r,rcond=None)[0];res=r-A@c
    hits=[(round(q,3),round(a,2),name,int(round((q-f0)/fo)),round(q-f0-round((q-f0)/fo)*fo,4)) for q,a in pk for name,f0 in(('9.747',9.7467),('19.493',19.4933),('38.987',38.987)) if abs((q-f0)/fo-round((q-f0)/fo))*fo<.02]
    # chance: number of matches at random comb offsets
    rng=np.random.default_rng(1);ch=[sum(min(abs(((q-f0)/fo+.5)%1-.5)*fo for f0 in o)<.02 for q,_ in pk) for o in rng.uniform(0,1,(500,3))]
    print(p,'in combs',len({h[0] for h in hits}),'of',len(pk),'; random offsets mean %.1f max %d'%(np.mean(ch),max(ch)))
    if '_83' in p or '_15' in p: print('  ',hits)
