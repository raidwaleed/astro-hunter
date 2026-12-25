import sys,sncosmo,pandas as pd,numpy as np
from astropy.table import Table
from astropy.cosmology import FlatLambdaCDM
C=FlatLambdaCDM(70,.3)
for o in sys.argv[1:]:
    d=pd.concat([pd.read_csv(f'fp_{o}.csv'),pd.read_csv(f'det_{o}.csv')]);d["mag"]=pd.to_numeric(d.mag);d["e_mag"]=pd.to_numeric(d.e_mag);d=d[(d.isdiffpos==1)&d.fid.isin([1,2,3])].drop_duplicates(['mjd','fid']).sort_values('mjd')
    f=10**(-.4*(d.mag-25));t=Table(dict(time=d.mjd.values,band=['ztf'+'?gri'[i] for i in d.fid],flux=f.values.astype(float),fluxerr=np.hypot((f*d.e_mag*.921).values.astype(float),(.04*f).values.astype(float)),zp=np.full(len(d),25.),zpsys=['ab']*len(d)))
    for zz in (.08,.12,.18,.21,.25,.3,.4,.5):
        try:
            m=sncosmo.Model('salt2');m.set(z=zz)
            r,fm=sncosmo.fit_lc(t,m,['t0','x0','x1','c'],bounds={'x1':(-3.5,3.5),'c':(-.35,.8)})
            mb=fm.source_peakmag('bessellb','ab');print(o,zz,'chi2 %.0f/%d'%(r.chisq,r.ndof),'x1 %.2f c %.2f mB %.2f'%(r.parameters[3],r.parameters[4],mb),'M_B(obs) %.2f'%(mb-C.distmod(zz).value))
        except Exception as e:print(o,zz,str(e)[:100])
