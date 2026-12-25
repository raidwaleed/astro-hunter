import pandas as pd,numpy as np,warnings; warnings.filterwarnings('ignore')
rng=np.random.default_rng(1)
a=pd.read_pickle('pop.pkl'); G=a.phot_g_mean_mag
q=a.Mass.notna()&(a.e_Mass/a.Mass<.12)&(a.alphaCat!='None')
a=a[q].copy(); G=G[q]
# vbroad excess: residual vs mag,Teff,feh for the full sample
s=a.vbroad.notna()&(a.vbroad<60); X=np.c_[np.ones(s.sum()),G[s],G[s]**2,a.Teff[s],a['[Fe/H]'][s],a.loggSpec[s]]
y=a.vbroad[s].values; m=np.isfinite(X).all(1); 
for _ in range(6):
    w=np.linalg.lstsq(X[m],y[m],rcond=None)[0]; r=y-X@w; sg=1.48*np.nanmedian(abs(r[m])); m=np.isfinite(X).all(1)&(abs(r)<3*sg)
a.loc[a.index[s],'vbx']=r; a.loc[a.index[s],'vbm']=X@w; sr=np.sqrt(sg**2*0+a.vbroad_error**2); a['vbs']=a.vbx/np.hypot(a.vbroad_error,.8)
print('vbroad resid scatter',sg); print(a[a.KIC.isin([8845313,5795626,8539201,12600075,8522050,10361019])][['KIC','vbroad','vbroad_error','vbm','vbx','vbs']])
rot=(a.vsini>3.5)|(a.vbs>3)|(a.cProt.notna())
orb=a.orb; hi=a.Mass>1.35; ar=a.alphaCat=='Arich'
print('N',len(a),'rot',rot.sum(),'orb',orb.sum(),'ar&hi',(ar&hi).sum())
obs=(ar&hi&rot&orb); print('multi-sign real',obs.sum(),a.KIC[obs].tolist(),' ar&hi&rot',a.KIC[ar&hi&rot].tolist())
print('among stars: rot frac Ar hi %.3f, Ar lo %.3f, Ap hi %.3f'%(rot[ar&hi].mean(),rot[ar&(a.Mass<1.2)].mean(),rot[~ar&hi].mean()))
# null A: shuffle chemistry label within (EvolSt, FeH irrelevant)
c1=[];c2=[];c3=[]
for _ in range(2000):
    x=a.groupby('EvolSt').alphaCat.transform(lambda v:rng.permutation(v.values))=='Arich'
    c1.append((x&hi).sum()); c2.append((x&hi&rot&orb).sum())
    # null B: keep alpha-rich & high mass; shuffle rot/orb among all alpha-rich
print('shuffle chem: ar&hi %.0f multi-sign %.2f +- %.2f'%(np.mean(c1),np.mean(c2),np.std(c2)))
ax=a[ar]; h=(ax.Mass>1.35).values; R=rot[ar].values;O=ax.orb.values; b=[];bo=[]
for _ in range(5000): p=rng.permutation(len(ax)); b.append((h&R[p]&O[rng.permutation(len(ax))]).sum()); bo.append((h&O[p]).sum())
print('shuffle rot,orb within arich: multi %.2f, P(>=obs) %.4f; orb expected %.1f obs %d P %.5f'%(np.mean(b),np.mean(np.array(b)>=obs.sum()),np.mean(bo),(h&O).sum(),np.mean(np.array(bo)>=(h&O).sum())))
# error tail: alpha rich masses intrinsic N(med,sig), mirrored low tail
for st in('RGB','RC'):
    z=ax[ax.EvolSt==st]; md=z.Mass.median(); z1=(z.Mass-md); print(st,len(z),'median',round(md,3),'M>1.35',(z.Mass>1.35).sum(),'mirror tail',(z.Mass<2*md-1.35).sum(),'expected gauss tail %.2f'%sum(1-__import__('scipy.stats',fromlist=['norm']).norm.cdf((1.35-md)/np.hypot(z.e_Mass,.08))))
a.to_pickle('pop2.pkl')
# companions
sol=ax[(ax.Mass>1.35)&ax.orb].copy(); 
def m2(f,M):
    x=np.linspace(.01,8,8000); return x[np.argmin(abs(x**3/(M+x)**2-f))]
o=[]
for _,r in sol.iterrows():
    fa=(r.a0/r.plx_o)**3/(r.P/365.25)**2 if r.a0==r.a0 else np.nan
    fs=1.036149e-7*r.K**3*r.P*(1-r.e**2)**1.5/(np.sin(np.radians(r.inc))**3 if r.inc==r.inc else 1) if r.K==r.K else np.nan
    o.append((r.KIC,r.EvolSt,r.Mass,r['[Fe/H]'],r['[a/Fe]'],r.P,r.e,fa,fs,m2(fa,r.Mass) if fa==fa else np.nan,m2(fs,r.Mass) if fs==fs else np.nan))
o=pd.DataFrame(o,columns='KIC st M feh afe P e fa fs m2_ast m2_rv'.split()); o.to_csv('companions.csv',index=False); print(o.round(3).to_string()); print(o[['m2_ast','m2_rv']].median())
