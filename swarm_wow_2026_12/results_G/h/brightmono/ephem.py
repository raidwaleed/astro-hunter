import numpy as np,search,pandas as pd,sys,fetch
q=pd.read_csv('allspoc.csv')
def lc(tic):
    T=[];F=[];S=[]
    for f in q[q.tic==tic].sort_values('sector').file:
        fetch.one(f); z=np.load('lc/'+f.replace('_lc.fits','.npz')); y=z['pdc']/np.nanmedian(z['pdc'])
        # running-median detrend 0.8 d
        t=z['t']; m=np.array([np.nanmedian(y[(abs(t-x)<.4)]) for x in t]); T.append(t);F.append(y/m-1);S.append(np.full(len(t),z['meta'][1]))
    return map(np.concatenate,(T,F,S))
if __name__=='__main__':
    tic=int(sys.argv[1]);lo,hi,dur=map(float,sys.argv[2:5]); t,f,s=lc(tic); g=np.isfinite(f)&(f<.003);t,f,s=t[g],f[g],s[g]
    sig=1.48*np.median(abs(f)); best=(0,)
    for P in np.exp(np.arange(np.log(lo),np.log(hi),dur/24*.25/3000)):
        k=((t%P)/P*int(P*24/dur*3)).astype(int); n=np.bincount(k);b=np.bincount(k,f); b3=b+np.roll(b,1)+np.roll(b,-1);n3=n+np.roll(n,1)+np.roll(n,-1)
        z=-b3/np.sqrt(np.maximum(n3,1))/sig; i=np.argmax(z)
        if z[i]>best[0]: best=(z[i],P,(i+.5)*P/int(P*24/dur*3))
    print(tic,best); z,P,t0=best; ph=(t-t0+P/2)%P-P/2
    for a in np.arange(-.2,.2,.0139): m=(ph>=a)&(ph<a+.0139); print(f"{(a+.007)*24:.2f}h {f[m].mean()*1e6:.0f}±{f[m].std()/m.sum()**.5*1e6:.0f}",end='; ')
    print()
    for u in np.unique(s): m=(s==u)&(abs(ph)<dur/48); e=np.round((t[m]-t0)/P); print(int(u),[(round(t0+k*P,2),round(-f[m][e==k].mean()*1e6)) for k in np.unique(e)])
    np.savez(f'eph_{tic}.npz',t=t,f=f,s=s,P=P,t0=t0)
