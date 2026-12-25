import numpy as np,pandas as pd,json
from pred import m2
d=pd.read_csv('sb.csv').drop_duplicates('source_id')
c=[-.4,-.2,0,.2,.4,.6,.8,1.0,1.2,1.5,2,2.5,3];T=[25000,14000,9700,8000,6900,6200,5500,5000,4600,4150,3700,3450,3200];BC=[-2.3,-.9,-.1,.05,.05,.02,-.05,-.13,-.25,-.5,-1.1,-1.7,-2.4]
d['MG']=d.g+5*np.log10(d.plx.clip(.05)/100)
d['T']=np.interp(d.bp_rp,c,T);L=10**(-.4*(d.MG+np.interp(d.bp_rp,c,BC)-4.74))
d['R1']=np.sqrt(L)*(5772/d['T'])**2
gi=(d.bp_rp>.9)&(d.MG<3.6)
d['M1']=np.where(gi,1.4,(10**(-.1*(d.MG-4.7))).clip(.3,20));d['giant']=gi
d['M2'],d['fm']=m2(d.period.values,d.eccentricity.values,d.k1.values,d.M1.values)
d['a']=215.03*((d.M1+d.M2)*(d.period/365.25)**2)**(1/3)
d['rp']=d.a*(1-d.eccentricity)
d['amp']=1e6*d.M2/d.M1*(d.R1/d.rp)**3
d['dphi']=np.hypot(d.t_periastron_error,1500/d.period*d.period_error)/d.period   # phase error at TESS epoch
print(d.t_periastron.describe())
d=d.sort_values('amp',ascending=False);d.to_csv('ranked.csv',index=False)
for lim in (100,300,1000,3000): print(lim,(d.amp>lim).sum(),((d.amp>lim)&(d.dphi<.03)).sum(),((d.amp>lim)&(d.dphi<.03)&(d.period>15)).sum())
print(d[(d.amp>1000)&(d.period>15)&(d.dphi<.05)][['source_id','solution_type','period','eccentricity','k1','k2','g','MG','bp_rp','R1','M1','M2','fm','rp','amp','dphi','ruwe','significance','flags']].head(50).to_string())
