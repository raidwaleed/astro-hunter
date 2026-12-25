import pandas as pd,numpy as np
r=pd.read_csv('per2.csv',keep_default_na=False,na_values=[''])
r['varred']=1-r.pw; r['good']=(r.nn_>=9)&(r.gap<.35)&(r.rms<0.25*r.K)&(r.rms<9)
r['uniq']=(1-r.pw)/(1-r.p2)
c=r[r.kind=='ctrl'];ok=(abs(c.P1/c.P-1)<.02);print('controls',len(c),'P match',ok.sum(),'good',c.good.sum(),'good&match',(ok&c.good).sum(),'good uniq<.4',(c.good&(c.uniq<.4)).sum(),(ok&c.good&(c.uniq<.4)).sum())
n=r[r.kind=='null'];print('null',len(n),'good',n.good.sum(),'good&uniq<.4',(n.good&(n.uniq<.4)).sum(),'and P>3',(n.good&(n.uniq<.4)&(n.P1>3)).sum())
a=r[r.kind=='cand'];print('cand',len(a),'good',a.good.sum(),'uniq',(a.good&(a.uniq<.4)).sum())
s=a[a.good].copy()
# primary mass rough
s['M1']=np.where(s.logg>3.7,(s.teff/5770)**1.6,1.2)
def m2(f,m1):
    x=np.geomspace(.01,100,4000);return x[np.searchsorted(x**3/(x+m1)**2,f)] if f<90 else 99
s['m2']=[m2(f,m) if m==m else np.nan for f,m in zip(s.fm,s.M1)]
s=s.sort_values('m2',ascending=False);s.to_csv('good.csv',index=False)
cc=['uid','ra','dec','P1','K','rms','uniq','gap','nn_','nexp_','fm','M1','m2','teff','logg','feh','phot_g_mean_mag','bp_rp','parallax','ruwe','sG','phot_variable_best_class']
print(s[cc].round(3).head(60).to_string(index=False))
