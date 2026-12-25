import numpy as np
for tic,ph0,h in((38125059,.4673,.035),(178938417,.4266,.05)):
    z=np.load(f'eph_{tic}.npz');t,f,s,P,t0=z['t'],z['f'],z['s'],float(z['P']),float(z['t0'])
    if tic==38125059:P=8.4873035;t0=3701.0532
    best=None
    for c in np.arange(ph0-.02,ph0+.02,.0005):
        x=((t-t0)/P-c+.5)%1-.5;x*=P;i=abs(x)<h;o=(abs(x)>.09)&(abs(x)<.3);d=f[o].mean()-f[i].mean();e=1.48*np.median(abs(f[i]-np.median(f[i])))*np.sqrt(3/i.sum())
        if best is None or d/e>best[0]:best=(d/e,c,d*1e6,e*1e6)
    print(tic,'secondary snr,phase,depth,err',np.round(best,4));c=best[1];x=((t-t0)/P-c+.5)%1-.5;x*=P
    for a in np.arange(-.16,.16,.02):m=(x>=a)&(x<a+.02);print(f'{(a+.01)*24:.1f}h {f[m].mean()*1e6:.0f}',end='; ')
    print()
    n=np.round((t-t0)/P-c);r=[]
    for u in np.unique(s):
        m=(s==u);i=m&(abs(x)<h);o=m&(abs(x)>.09)&(abs(x)<.3)
        if i.sum()>5:print(int(u),round((f[o].mean()-f[i].mean())*1e6),'+-',round(f[i].std()/np.sqrt(i.sum()/2)*1e6),end=' | ')
    print()
