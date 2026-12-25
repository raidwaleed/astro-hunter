import glob,numpy as np,matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from astropy.io import fits
G={'116633596':'63050396582018274','67617330':'63050395023328115','75983028':'27021598053246153','67848554':'63050395026926753','91797630':'63050395795563767','93024263':'63050395805859940'}
fig,ax=plt.subplots(6,3,figsize=(20,24),gridspec_kw={'width_ratios':[3,1,1]})
for a,(k,s) in zip(ax,G.items()):
    for j,f in enumerate(sorted(glob.glob(f'dl/spec/*{s}.fits'))):
        h=fits.open(f); d=h[1].data; w=10**d['loglam']; fl=d['flux'].astype(float); iv=d['ivar']
        if j==0 and k=='116633596': print([x.name for x in h][:12],len(h))
        fl[iv<=0]=np.nan; n=5; m=len(w)//n*n; wb=w[:m].reshape(-1,n).mean(1); fb=np.nanmean(fl[:m].reshape(-1,n),1); md=np.nanmedian(fl[(w>5000)&(w<6000)])
        l=f.split('-')[2]; a[0].plot(wb,fb/md+j*.7,lw=.6,label=l)
        for b,c in ((a[1],6562.8),(a[2],4861.3)):
            q=(w>c-90)&(w<c+90); x=(w[q]/c-1)*299792/(1.000277); x=(w[q]/(c*1.000277)-1)*299792 if c==6562.8 or 1 else x
            y=fl[q]/np.nanmedian(fl[q]); b.plot(x,y+j*.4,lw=.7)
            b.axvline(0,color='k',lw=.3); b.set_xlim(-3500,3500)
    a[0].set_ylim(-.2,6); a[0].set_title(k); a[0].legend(fontsize=7); a[0].set_xlim(3600,10300)
    for l in (4686,5876,6678,5411,4541,5801,4650): a[0].axvline(l,color='gray',lw=.3)
plt.tight_layout(); plt.savefig('spec.png',dpi=55)
