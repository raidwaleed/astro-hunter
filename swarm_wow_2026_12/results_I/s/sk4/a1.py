from w import *
import time
d=pd.read_parquet('cmp.parquet');sel=pd.read_parquet('sel.parquet')
num=int(sys.argv[1]); T,K,al,sun,sep=build(num,d,sel)
print(num,'n',len(T),'win',T.win.nunique(),'maxsep deg',sep,'med se mas',T.se.median(),'km/mas',T.kpm.median(),'rms mas',T.y.std(),'baseline',T.t.max()-T.t.min(),'fixed sd per ccd',T.sd.median())
for fl in (0,.3,.6):
  for ex in (False,True):
    m=M(T,K,al,sun,fl,ex); t0=time.time(); fs=np.arange(1/120,2.5,.15/1850)
    if fl!=.3 or ex: 
        fs=np.arange(.3,.35,.05/1850)
    g=prepgrid(m,fs); c,a=scanc(m,fs,g,m.y[:,None]); c=c[:,0];q=c.copy();o=[]
    for _ in range(8):
        i=q.argmin(); o.append((round(1/fs[i],4),round(q[i],1))); q[abs(fs-fs[i])<.002]=9e9
    i=c.argmin(); P=1/fs[i]; print('floor',fl,'sunterm',ex,'chi2_0 %.1f'%m.c0,'best',o,'%.0fs'%(time.time()-t0))
    f=lambda x:m.circX(x[0],np.array([np.cos(x[2])*np.cos(x[1]),np.cos(x[2])*np.sin(x[1]),np.sin(x[2])]))
    def cost(x):
        X=f(x); k,*_=np.linalg.lstsq(X,m.y,rcond=None); return m.y-X@k
    p=g[0][a[i,0]]; s=least_squares(cost,[P,np.arctan2(p[1],p[0]),np.arcsin(p[2])],x_scale=[1e-3,.1,.1]); k,*_=np.linalg.lstsq(f(s.x),m.y,rcond=None)
    J=np.linalg.inv(s.jac.T@s.jac); l,b=s.x[1:]; eq=np.array([np.cos(b)*np.cos(l),np.cos(b)*np.sin(l),np.sin(b)]); e=np.radians(23.43928); ec=np.array([eq[0],eq[1]*np.cos(e)+eq[2]*np.sin(e),-eq[1]*np.sin(e)+eq[2]*np.cos(e)])
    print('  refined P %.5f +- %.5f  amp km %.2f  pole ecl (%.0f,%.0f) chi2 %.1f'%(s.x[0],J[0,0]**.5,np.hypot(*k),np.degrees(np.arctan2(ec[1],ec[0]))%360,np.degrees(np.arcsin(ec[2])),2*s.cost))
T.to_pickle(f'T{num}.pkl')
