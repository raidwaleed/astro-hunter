"""Flat or V?  Ingress fraction of a trapezoid (0 box, 0.5 V), all sectors of TIC 410308061 (QLP) and SPOC S13."""
import numpy as np,measure as M
from lc import load_star
P,T0,D=0.8921262,0.0532612642,0.0399
m,g=load_star(410308061,[],'cache_f');c=M.clean_masked(g,'det',P,T0,D);red=M.measure(g,P,T0,D);print({k:red[k] for k in ('depth_ppm','err_ppm','snr_red','half_sig','half_ppm','sec_sig','odd_ppm','even_ppm','oe_sig','ntr','frac_pos','shape')})
t,r,e=(np.concatenate([x[k] for x in c]) for k in(1,2,3));e=e*red['red']
cad=np.concatenate([np.full(len(x[1]),max(10,np.median(np.diff(x[1]))*1440)) for x in c])/1440
def trap(x,d,w,q):
    x=np.abs(x);a=w/2;b=w/2-q*w
    return -d*np.clip((a-x)/max(a-b,1e-5),0,1)
def model(P2,T,w,q,off=0):
    y=0
    for s in np.linspace(-.5,.5,7):y=y+trap(M.phase_d(t+s*cad,P2,T),1,w,q)/7
    return y
k=np.abs(M.phase_d(t,P,T0))<.13;t,r,e,cad=t[k],r[k],e[k],cad[k]
res=[]
for T in T0+np.linspace(-.004,.004,5):
  for w in np.arange(.026,.06,.002):
    for q in np.arange(0.01,.51,.05):
        y=model(P,T,w,q);A=np.c_[y,np.ones(len(y))]/e[:,None];s,*_=np.linalg.lstsq(A,r/e,rcond=None);res.append((np.sum((r/e-A@s)**2),q,w*24,s[0]*1e6))
res=np.array(res);b=res[res[:,0].argmin()];print('best chi2 %.1f ingress %.2f dur %.2f h depth %.0f'%tuple(b),'n',len(t))
for q in np.unique(res[:,1].round(2)):print('q=%.2f dchi2 %.1f'%(q,res[res[:,1].round(2)==q][:,0].min()-b[0]),end=' | ')
print();L=np.exp(-.5*(res[:,0]-b[0]));print('P(ingress<0.35)=%.2f'%(L[res[:,1]<.35].sum()/L.sum()))
