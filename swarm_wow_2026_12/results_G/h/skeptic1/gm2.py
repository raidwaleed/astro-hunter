import pandas as pd,numpy as np
g=pd.read_pickle('gm.pkl'); r='ruwe_4' if 'ruwe_4' in g else 'ruwe'
g=g[(g.parallax>.3)&(g[r]<1.3)].copy()
MG=g.phot_g_mean_mag+5*np.log10(g.parallax/100)
R=np.where(g.Radius.notna(),g.Radius,np.nan); 
X=np.c_[np.ones(len(g)),-.2*MG,g.bp_rp-1.2,(g.Teff-4850)/1000,g['[Fe/H]']]; y=np.log10(R)
ok=np.isfinite(y)&np.isfinite(X).all(1)
for _ in range(4): c=np.linalg.lstsq(X[ok],y[ok],rcond=None)[0]; res=y-X@c; ok&=np.abs(res)<3*np.nanstd(res[ok])
print('coef',c.round(3),'scatter dex',res[ok].std().round(4),ok.sum())
g['Rg']=10**(X@c); g['Mg']=(g.Numax.fillna(g.yNu)/3090)*g.Rg**2*(g.Teff/5772)**.5
g['Mdn']=(g.DNu/135.1)**2*g.Rg**3
sc=np.nanmedian(g.Mg/g.Mass); print('Mg/Mass median',sc, 'scatter',np.nanstd(np.log(g.Mg/g.Mass)[ok]).round(3)); g['Mg']/=sc; g['Mdn']/=np.nanmedian(g.Mdn/g.Mass)
# degenerate sequence
b=g[(g.lM<1.25)]; p=np.polyfit(b.DNu,b.lDP,1); g['ex']=g.lDP-np.polyval(p,g.DNu)
for _ in range(2):
    k=(g.lM<1.25)&(g.ex.abs()<2); p=np.polyfit(g[k].DNu,g[k].lDP,1); g['ex']=g.lDP-np.polyval(p,g.DNu)
print('seq',p,'scatter',g[k].ex.std())
q=g[g.ex>4].sort_values('Mg'); print(q[['KIC','DNu','Numax','Mass','lM','RGBcorM','Mg','Mdn','lDP','gDP','vDP','ex','[Fe/H]',r]].round(2).to_string())
h=g[(g.lM>1.35)&(g.DNu>14)&(g.ex>-3)]; print('excess by Yu mass:'); print(h.groupby(pd.cut(h.lM,[1.35,1.4,1.45,1.5,1.55,1.6,1.7,1.9])).ex.describe().round(2).to_string())
