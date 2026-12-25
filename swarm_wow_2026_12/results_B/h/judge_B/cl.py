import pandas as pd,numpy as np
d=pd.read_csv('/tmp/claude-0/s/854750980278/scratchpad/wow/h/clusterdark/stock2_members_ccats.csv')

d['p']=d.parallax-d.tentative_parallax_bias
s=d[d.source_id==465093354131112960].iloc[0]; print(len(d))
c=d[(d.phot_g_mean_mag<15)&(d.ruwe<1.4)]
K=4.74047
def xyz(d):
    r,e=np.radians(d.ra),np.radians(d.dec);D=1000/d.p
    return np.c_[np.cos(e)*np.cos(r),np.cos(e)*np.sin(r),np.sin(e)]*np.asarray(D)[...,None]
def basis(r,e):
    r,e=np.radians(r),np.radians(e)
    return np.array([-np.sin(r),np.cos(r),0]),np.array([-np.sin(e)*np.cos(r),-np.sin(e)*np.sin(r),np.cos(e)]),np.array([np.cos(e)*np.cos(r),np.cos(e)*np.sin(r),np.sin(e)])
cen=np.median(xyz(c),0); X=xyz(c); R=np.linalg.norm(X-cen,axis=1); core=c[R<12]
rv=np.median(core.radial_velocity.dropna()); print('core',len(core),'rv',rv,'N rv',core.radial_velocity.notna().sum())
A=[];b=[]
for _,q in core.iterrows():
    u,v,l=basis(q.ra,q.dec); A+=[u,v]; b+=[K*q.pmra/q.p,K*q.pmdec/q.p]
l=[basis(q.ra,q.dec)[2] for _,q in core[core.radial_velocity_error<1].iterrows()]; A+=[x/2 for x in l]; b+=list(core[core.radial_velocity_error<1].radial_velocity/2)
A=np.array(A);b=np.array(b);w=np.ones(len(b),bool)
for _ in range(10):
    V=np.linalg.lstsq(A[w],b[w],rcond=None)[0]; r=b-A@V; w=abs(r)<3*r[w].std()
u,v,l=basis(s.ra,s.dec); print('dv',K*s.pmra/s.p-u@V,K*s.pmdec/s.p-v@V,'pred rv',l@V,'scatter',r[w].std())
D=np.linalg.norm(xyz(pd.DataFrame([s]))-cen); print('dist',D,'frac nearer',(R<D).mean(), 'centre',1000/np.linalg.norm(cen),'plx',s.p,'MG',s.phot_g_mean_mag+5*np.log10(s.p)-10)
n=c[(abs(c.phot_bp_mean_mag-c.phot_rp_mean_mag-(s.phot_bp_mean_mag-s.phot_rp_mean_mag))<.04)]; print('MG med',np.median(n.phot_g_mean_mag+5*np.log10(n.p)-10),len(n))
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
f,a=plt.subplots(1,3,figsize=(16,5))
x=d.phot_bp_mean_mag-d.phot_rp_mean_mag
a[0].plot(x,d.phot_g_mean_mag+5*np.log10(d.p)-10,'k.',ms=2);a[0].plot(s.phot_bp_mean_mag-s.phot_rp_mean_mag,s.phot_g_mean_mag+5*np.log10(s.p)-10,'r*',ms=14);a[0].set(xlim=(-.3,3.5),ylim=(14,-3),xlabel='BP-RP',ylabel='M_G',title='Stock 2 members; star = J0230+5950')
a[1].plot(c.pmra,c.pmdec,'k.',ms=3);a[1].plot(s.pmra,s.pmdec,'r*',ms=14);a[1].set(xlabel='pmRA',ylabel='pmDec')
a[2].hist(c.p,60);a[2].axvline(s.p,c='r');a[2].set(xlabel='bias-corrected parallax (mas)')
plt.savefig('cl.png',dpi=70)
