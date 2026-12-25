import numpy as np, pandas as pd
g=pd.read_pickle('boss_good.pkl'); b=np.load('dl/bn_h1.npz')
b=pd.DataFrame({k:b[k] for k in ['spectrum_pk','bn_v_r','e_bn_v_r','teff','logg','fe_h','flag_bad']}).drop_duplicates('spectrum_pk').rename(columns={'teff':'bteff','logg':'blogg','fe_h':'bfeh'})
g=g.merge(b,on='spectrum_pk',how='left'); print('bossnet matched',g.bn_v_r.notna().mean())
o=(g.v-g.bn_v_r); print('XCSAO-BN med,mad',np.nanmedian(o),1.4826*np.nanmedian(abs(o-np.nanmedian(o))))
# error model: binned scatter floor
tb=np.digitize(g.xcsao_teff,[4000,5000,6500,8000,12000]); sb=np.digitize(g.snr,[15,30,60])
F=np.array([[7.3,4.3,2.6,2.0],[6.3,3.5,2.3,2.0],[6.5,3.9,2.7,2.2],[12.7,7.6,6.1,4.7],[18.4,11,8.3,6.3],[18.4,11,8.3,6.3]])
g['s']=1.4*F[tb,sb]+2
g['sb_']=np.hypot(g.e_bn_v_r.clip(1,200),g.s)
q=pd.read_csv('fieldnights.csv').set_index('fm'); g['fm']=g.fieldid.astype(np.int64)*100000+g.mjd
g=g.join(q[['med','fbig','nbig','n']].rename(columns={'n':'nf'}),on='fm')
bad=(g.med.abs()>15)|((g.fbig>.03)&(g.nbig>=3))|(g.fbig>.15)&(g.nbig>=2)|~(g.nf>=5)
print('visits dropped (bad field-night)',bad.sum(),'field-nights',g.fm[bad].nunique()); g=g[~bad].copy(); g['v']-=g.med; g['bn_v_r']-=g.med
g=g[g.groupby('sdss_id').v.transform('size')>=2]
rng=np.random.default_rng(1)
def stat(g,bn):
    g=g.assign(bn=bn); f=g.groupby('sdss_id'); g['vm']=g.v-f.v.transform('median'); g['bm']=g.bn-f.bn.transform('median')
    ih=f.v.idxmax(); il=f.v.idxmin(); H=g.loc[ih].set_index('sdss_id'); L=g.loc[il].set_index('sdss_id')
    r=pd.DataFrame({'n':f.size(),'dv':H.v-L.v,'sig':(H.v-L.v)/np.hypot(H.s,L.s),'dbn':H.bn-L.bn,'vlo':L.v,'vhi':H.v,'mlo':L.mjd,'mhi':H.mjd})
    g['c']=(g.v-g.bn-(np.nanmedian(g.v-g.bn))).abs()<np.maximum(20,3*g.s)
    r['nagree']=g.c.groupby(g.sdss_id).sum()
    return r
r=stat(g,g.bn_v_r)
sel=lambda r:(r.dv>80)&(r.sig>7)&((r.dbn/r.dv).between(.75,1.25))&(r.nagree>=np.maximum(2,.75*r.n))
print('stars',len(r),'dv>80&sig>7',((r.dv>80)&(r.sig>7)).sum(),'pass',sel(r).sum(),'n>=3',(sel(r)&(r.n>=3)).sum())
# null: shuffle BossNet residual among visits of the same star class (random visit of another star, recentred)
off=g.bn_v_r-g.groupby('sdss_id').bn_v_r.transform('median'); med=g.groupby('sdss_id').bn_v_r.transform('median')
rn=stat(g,med+rng.permutation(off.values)); print('NULL1 bossnet offsets shuffled: pass',sel(rn).sum(),'n>=3',(sel(rn)&(rn.n>=3)).sum())
h=g.copy(); offx=g.v-g.groupby('sdss_id').v.transform('median')
cols=['gaia_dr3_source_id','ra','dec','l','b','plx','e_plx','g_mag','bp_mag','rp_mag','j_mag','k_mag','gaia_v_rad','ebv','r_med_geo','r_lo_geo','r_hi_geo','n_neighborhood']
m=g.groupby('sdss_id').agg({**{c:'first' for c in cols},'xcsao_teff':'median','xcsao_logg':'median','xcsao_rxc':'min','bteff':'median','blogg':'median','bfeh':'median','snr':'median'})
r=r.join(m); r['T']=r.bteff.where(r.bteff.between(3000,12000),r.xcsao_teff)
G0=r.g_mag-2.5*r.ebv.clip(0,3); d=r.r_med_geo; r['MG']=G0-5*np.log10(d/10)
bc=np.interp(r['T'],[3200,3500,4000,4500,5000,5500,6000,7000,8000,10000],[-2,-1.3,-.65,-.33,-.15,-.03,.03,.05,0,-.3])
L=10**(-.4*(r.MG+bc-4.74)); r['R']=np.sqrt(L)*(5772/r['T'])**2; r['pq']=r.plx/r.e_plx
r['M1']=np.where(r.R>2.2,1.0,np.clip(r.R,.15,1.6)); r['Pmin']=.35*np.sqrt(r.R**3/r.M1)
r['fmin']=1.036e-7*(r.dv/2)**3*r.Pmin
def m2(f,m1):
    lo,hi=1e-3,1e3
    for _ in range(60):
        c=np.sqrt(lo*hi); lo,hi=(c,hi) if c**3/(c+m1)**2<f else (lo,c)
    return lo
c=r[sel(r)].copy(); c['m2min']=[m2(f,m) if np.isfinite(f) else np.nan for f,m in zip(c.fmin,c.M1)]
c.sort_values('m2min',ascending=False).to_csv('cands2.csv'); g[g.sdss_id.isin(c.index)].to_pickle('cand_visits2.pkl')
V=pd.concat([g.loc[g[g.sdss_id.isin(c.index)].groupby('sdss_id').v.idxmax()],g.loc[g[g.sdss_id.isin(c.index)].groupby('sdss_id').v.idxmin()]]); vc=V.fm.value_counts(); print('field-night concentration of extremes:',vc.head(8).to_dict()); print('n dist',c.n.value_counts().head(8).to_dict()) 
S=['n','dv','sig','dbn','g_mag','T','blogg','MG','R','pq','Pmin','fmin','m2min','gaia_v_rad','b','gaia_dr3_source_id']
pd.set_option('display.width',250); print(c[(c.pq>5)&(c.n>=3)&(c.Pmin>0)].sort_values('m2min',ascending=False)[S].head(45).round(2).to_string())
