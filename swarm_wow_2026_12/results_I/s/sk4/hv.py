from per import *
import sys
n=int(sys.argv[1]); o=pd.read_pickle(f'o{n}.pkl'); f0=float(sys.argv[2]); N=len(o)
# refine with full nuisances
def ref(q,h,f0,wd=.0015,m=241):
    F=np.linspace(f0-wd,f0+wd,m); c=[full(q,f,h)[0] for f in F]; i=int(np.argmin(c)); return F[i],c[i]
c0,d0,_,_=full(o,1,[]); f1,c1=ref(o,[1],f0); c1,d1,k,_=full(o,f1,[1]); print(n,'N',N,'chi2 none %.0f/%d sin %.0f/%d'%(c0,d0,c1,d1),'f',f1,'amp p2p %.3f'%(2*np.hypot(*k)))
print('P: 1max %.5f 2max %.5f 3max %.5f 4max %.5f h'%tuple(24*m/f1 for m in (1,2,3,4)))
s2=c1/d1
from scipy.stats import f as Fd
for lab,hh in [('add 1/2 (2max/rot odd)',[1,.5]),('add 1.5',[1,1.5]),('add 2',[1,2]),('.5+1.5',[1,.5,1.5]),('1/3,2/3',[1,1/3,2/3]),('1/4,3/4',[1,.25,.75]),('1/4..3/4',[1,.25,.5,.75])]:
    c,dd,kk,_=full(o,f1,hh); p=2*(len(hh)-1); Fv=(c1-c)/p/(c/dd); print('  %-24s dchi2/s2 %.1f p=%.2g amps(semi) %s'%(lab,(c1-c)/s2,Fd.sf(Fv,p,dd),[round(float(np.hypot(kk[2*i],kk[2*i+1])),3) for i in range(len(hh))]))
print('aliases (full nuisance chi2, dchi2 from best / s2):')
for df in (-2.0055,-2,-1.0027,-1,1,1.0027,2,2.0055,24*60/106.5,-24*60/106.5): 
    F,c=ref(o,[1],f1+df,.006,121); print('   %+.3f -> f %.4f +%.0f'%(df,F,(c-c1)/s2),end=';')
print()
groups={'F51/F52':o.stn.isin(['F51','F52']),'ATLAS':o.stn.isin(['T05','T08','W68','M22','R17']),'CSS(703,G96,V00,I52)':o.stn.isin(['703','G96','V00','I52']),'G45':o.stn=='G45','D29':o.stn=='D29','P07':o.stn=='P07','ZTF':o.stn=='I41','704':o.stn=='704','not PS':~o.stn.isin(['F51','F52']),'not PS/CSS':~o.stn.isin(['F51','F52','703','G96']),'t<med':o.t<o.t.median(),'t>med':o.t>=o.t.median()}
T=o.t.max()-o.t.min(); fs=np.arange(f1-8,f1+8,.2/T)
for g,mk in groups.items():
    q=o[mk]
    if len(q)<25: print('  ',g,len(q),'too few'); continue
    P=scan(q,fs); pk=peaks(fs,P,len(q),3); near=np.abs(fs-f1)<.0006; c,dd,kk,_=full(q,f1,[1]); c00,d00,_,_=full(q,f1,[]); 
    print('   %-20s N %d top3 %s | at f: lp %.1f amp %.3f phase %.0f'%(g,len(q),[(float(a),float(b)) for a,b in pk],lp(P[near].max(),len(q)),2*np.hypot(*kk),np.degrees(np.arctan2(kk[1],kk[0]))))
