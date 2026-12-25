import numpy as np,pandas as pd
pd.set_option('display.width',250)
z=np.load('dl/corv_h1.npz'); d=pd.DataFrame({k:z[k] for k in z.files}); d=d[np.isfinite(d.v_rad)&(d.e_v_rad>0)&(d.sdss_id>0)].drop_duplicates('spectrum_pk')
m=np.load('dl/mwm_h1.npz'); m=pd.DataFrame({k:m[k] for k in ['spectrum_pk','fieldid','spec_file','tai_beg','zwarning_flags']}).drop_duplicates('spectrum_pk'); d=d.merge(m,on='spectrum_pk',how='left')
q=pd.read_csv('fieldnights.csv').set_index('fm'); d['fm']=d.fieldid.fillna(-1).astype(np.int64)*100000+d.mjd; d=d.join(q[['med','fbig','nbig','n']].rename(columns={'n':'nf'}),on='fm')
print('corv visits',len(d),'WDs',d.sdss_id.nunique())
bad=(d.med.abs()>15)|((d.fbig>.1)&(d.nbig>=3)); d=d[~bad&(d.snr>8)&(d.e_v_rad<60)&(d.v_rad.abs()<1200)&(d.rchi2<3)]; d['med']=d.med.fillna(0); d['v']=d.v_rad-d.med
d=d[d.groupby('sdss_id').v.transform('size')>=2].sort_values(['sdss_id','mjd']); f=d.groupby('sdss_id'); x=(f.v.diff()/np.hypot(d.e_v_rad,f.e_v_rad.shift())).dropna(); k=1.4826*np.median(abs(x)); print('multi WDs',d.sdss_id.nunique(),'norm scatter of consecutive dv/e',k)
d['s']=np.hypot(d.e_v_rad*max(k,1),8); f=d.groupby('sdss_id'); H=d.loc[f.v.idxmax()].set_index('sdss_id'); L=d.loc[f.v.idxmin()].set_index('sdss_id')
w=1/d.s**2; mu=(d.v*w).groupby(d.sdss_id).sum()/w.groupby(d.sdss_id).sum(); chi=((d.v-d.sdss_id.map(mu))**2*w).groupby(d.sdss_id).sum()
r=pd.DataFrame({'n':f.size(),'dv':H.v-L.v,'sig':(H.v-L.v)/np.hypot(H.s,L.s),'chi2':chi}).join(f.agg({'g_mag':'first','bp_mag':'first','rp_mag':'first','teff':'median','logg':'median','snr':'median','rchi2':'max','plx':'first','e_plx':'first','ra':'first','dec':'first','gaia_dr3_source_id':'first'}))
r['MG']=r.g_mag+5*np.log10(r.plx/100); r['bprp']=r.bp_mag-r.rp_mag
from scipy.stats import chi2; r['lp']=chi2.logsf(r.chi2,r.n-1)/np.log(10)
c=r[(r.sig>5)&(r.dv>100)&(r.lp<-6)].sort_values('sig',ascending=False); print('pass',len(c),'n>=3',(c.n>=3).sum())
# null: swap normalised residuals between WDs
rng=np.random.default_rng(2); res=((d.v-d.sdss_id.map(mu))/d.s); core=res[~d.sdss_id.isin(c.index)].values; cnt=[]
for t in range(20):
    e=rng.choice(core,len(d))*d.s.values; y=pd.Series(e,index=d.index); a=y.groupby(d.sdss_id); m1=(y*w).groupby(d.sdss_id).sum()/w.groupby(d.sdss_id).sum(); ch=((y-d.sdss_id.map(m1))**2*w).groupby(d.sdss_id).sum()
    ih,il=a.idxmax(),a.idxmin(); D=y[ih].values-y[il].values; S=np.hypot(d.s[ih].values,d.s[il].values); cnt.append(((D/S>5)&(D>100)&(chi2.logsf(ch.values,a.size().values-1)/np.log(10)<-6)).sum())
print('null passes per trial',np.mean(cnt),max(cnt))
c.to_csv('wd_cands.csv'); d[d.sdss_id.isin(c.index)].to_pickle('wd_visits.pkl')
print(c[['n','dv','sig','lp','g_mag','bprp','MG','teff','logg','snr','rchi2','ra','dec','gaia_dr3_source_id']].head(45).round(2).to_string())
