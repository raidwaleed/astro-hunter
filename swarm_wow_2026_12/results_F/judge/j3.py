import pandas as pd,numpy as np
from astropy.timeseries import LombScargle as LS
d=pd.read_parquet('f/ep_00.parquet'); rng=np.random.default_rng(0)
def clean(t,y,e):
    k=np.isfinite(y)&(e>0);t,y,e=t[k],y[k],e[k];k=abs(y-np.median(y))<5*1.4826*np.median(abs(y-np.median(y)));return t[k],y[k],e[k]
import sys
for n,i,P0 in[x for x in(('J2022',2058001302926573568,8.8579918),('J0353',3302538209462061696,29.13324),('J1620',4463278341254993920,24.405878)) if x[0]==sys.argv[1]]:
    g=d[(d.source_id==i)&(d.g_flux>0)]; F=g.g_flux/g.g_flux.median()
    tg,yg,eg=clean(g.g_obs_time.values+55197.0,F.values,(g.g_flux_error/g.g_flux.median()).values)
    fr=np.arange(15,200,1e-4); p=LS(tg,yg,eg).power(fr,method='fast'); b=fr[p.argmax()]
    print('==',n,'Gaia n',len(tg),'blind best P=%.5f min pow %.3f'%(1440/b,p.max()),end=' ')
    q=p.copy(); q[abs(fr-b)<.01]=0; print('next %.3f at P=%.4f'%(q.max(),1440/fr[q.argmax()]),end=' ')
    mx=[LS(tg,yg[s],eg[s]).power(fr[::1],method='fast').max() for s in (rng.permutation(len(yg)) for _ in range(3))]; print('shuffle max %.3f'%max(mx))
    f0=1440/P0
    z=pd.read_csv(n+'_ztf.csv'); 
    for fl in('zg','zr','zi'):
        T=[];Y=[];E=[]
        for o,h in z[z.filt==fl].groupby('oid'):
            f=10**(-.4*(h.mag-h.mag.median())); a=clean(h.mjd.values,f.values,(f*h.err/1.0857).values)
            T.append(a[0]);Y.append(a[1]);E.append(a[2])
        if not T: continue
        T,Y,E=map(np.concatenate,(T,Y,E))
        fr2=np.arange(15,200,1e-4); p=LS(T,Y,E).power(fr2,method='fast'); b=fr2[p.argmax()]
        ff=np.arange(f0-.002,f0+.002,2e-6) ; pp=LS(T,Y,E).power(ff); fb=ff[pp.argmax()]
        A=np.c_[np.ones(len(T)),np.sin(2*np.pi*fb*T),np.cos(2*np.pi*fb*T)];W=1/E**2;C=np.linalg.inv((A.T*W)@A);c=C@(A.T@(W*Y));amp=np.hypot(c[1],c[2]);chi=(W*(Y-A@c)**2).sum()/(len(T)-3)
        print('  ',fl,len(T),'blind P=%.5f pow %.3f | local P=%.6f pow %.3f semi-amp %.2f+-%.2f%%'%(1440/b,p.max(),1440/fb,pp.max(),100*amp,100*np.sqrt(C[1,1]*chi)), '| at f/2 %.3f 2f %.3f'%tuple(LS(T,Y,E).power(np.arange(x-.0005,x+.0005,1e-6)).max() for x in(fb/2,2*fb)))
    A=np.c_[np.ones(len(tg)),np.sin(2*np.pi*f0*tg),np.cos(2*np.pi*f0*tg)];c=np.linalg.lstsq(A,yg,rcond=None)[0];print('  Gaia G semi-amp %.2f%%'%(100*np.hypot(*c[1:])))
g=d[d.source_id==506347305284704896].sort_values('g_obs_time');print('fader G first/last',g.g_mag.dropna().iloc[[0,-1]].values, 'MJD',55197+g.g_obs_time.dropna().iloc[[0,-1]].values)
z=pd.read_csv('fader_ztf.csv');z['yr']=(2000+(z.mjd-51544)/365.25).astype(int);print(z.pivot_table(index='yr',columns='filt',values='mag',aggfunc='median').round(2))
for i in(5495323759453731328,4803275133590057472):
    g=d[d.source_id==i].sort_values('g_obs_time');m=(55197+g.g_obs_time).round(1);print(i);print(pd.DataFrame(dict(mjd=m,G=g.g_mag.round(4),BP=g.bp_mag.round(4),RP=g.rp_mag.round(4),flag=g.transit_proc_flags)).dropna().iloc[::1].to_string(index=False)[:3800])
