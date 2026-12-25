from ph import *
P0=3.969451;T0=2181.110088
def clean(t,f,P=P0,T0_=T0,dur=1.45/24):
    # 10-min bins, biweight-ish running median 0.8 d masking transit
    tb,fb,c=binn(t,f,1/144); ph=(tb-T0_+P/2)%P-P/2; out=abs(ph)>dur*.75; tr=np.full(len(tb),np.nan)
    for i,a in enumerate(tb):
        g=out&(abs(tb-a)<.45)
        if g.sum()>30 and g[tb>a].any() and g[tb<a].any(): 
            z=np.polyfit(tb[g]-a,fb[g],2); r=fb[g]-np.polyval(z,tb[g]-a); k=abs(r)<3.5*1.4826*np.median(abs(r)); z=np.polyfit(tb[g][k]-a,fb[g][k],2); tr[i]=z[-1]
    y=fb/tr; ok=np.isfinite(y); s=1.4826*np.median(abs(y[ok]-1)); ok&=(y<1+4*s)&(y>1-6*s)
    return tb[ok],y[ok]
def depth(t,y,P=P0,T0_=T0,dur=1.36/24,off=0):
    ph=(t-T0_-off+P/2)%P-P/2; i=abs(ph)<dur/2; o=(abs(ph)>dur)&(abs(ph)<6*dur); 
    return 1-y[i].mean()/y[o].mean(), y[o].std()*np.sqrt(1/i.sum()+1/o.sum()), i.sum()
if __name__=='__main__':
    import os
    al={}
    for s in (4,5,6,31,32,33,64,67,87,94,98):
        row=[]
        for kind in ('ts','q'):
            f=f'spocD/{kind}_{s}.fits'
            if not os.path.exists(f): row.append('   --      ');continue
            h=fits.open(f);d=h[1].data
            if kind=='ts': t,fl,q=d['TIME'],d['PDCSAP_FLUX'],d['QUALITY']
            else: t,fl,q=d['TIME'],d['SAP_FLUX'],d['QUALITY']
            ok=np.isfinite(t)&np.isfinite(fl)&(q==0); tt,y=clean(t[ok].astype(float),fl[ok].astype(float)/np.nanmedian(fl[ok])); al.setdefault(kind,[]).append((tt,y)); D,e,n=depth(tt,y); row.append('%5.0f+-%3.0f (%d)'%(D*1e6,e*1e6,n))
        t,F,x,y0,h=load(f'cut/D_{s}.fits',80.04421,-50.61488)
        for r in (1.1,1.8,2.6):
            fl=phot(F,x,y0,r)[0]; tt,y=clean(t,fl/np.median(fl)); al.setdefault(r,[]).append((tt,y)); D,e,n=depth(tt,y); row.append('%5.0f+-%3.0f'%(D*1e6,e*1e6))
        print(s,row,flush=True)
    for k,v in al.items():
        t=np.concatenate([a for a,b in v]);y=np.concatenate([b for a,b in v]); np.savez(f'D_{k}.npz',t=t,y=y)
        D,e,n=depth(t,y); null=np.array([depth(t,y,off=o)[0] for o in np.arange(.1,3.87,.03)]); n_=np.floor((t-T0+P0/2)/P0).astype(int)
        od,ev=n_%2==1,n_%2==0; sec=depth(t,y,off=P0/2)
        print(k,'depth %.0f+-%.0f ppm  null scatter %.0f max %.0f => %.1f sigma; odd %.0f+-%.0f even %.0f+-%.0f; sec %.0f'%(D*1e6,e*1e6,null.std()*1e6,null.max()*1e6,D/null.std(),*[q*1e6 for q in depth(t[od],y[od])[:2]],*[q*1e6 for q in depth(t[ev],y[ev])[:2]],sec[0]*1e6))
        # local period search
        best=max(((depth(t,y,P=p,T0_=t0)[0]/depth(t,y,P=p,T0_=t0)[1],p,t0) for p in P0+np.arange(-8,9)*2e-4*.5 for t0 in T0+np.arange(-4,5)*.01)); print('   best S/N %.1f P=%.5f T0=%.3f'%best)
