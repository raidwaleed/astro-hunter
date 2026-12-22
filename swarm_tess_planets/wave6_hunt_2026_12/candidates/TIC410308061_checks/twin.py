import numpy as np,measure as M
from lc import load_star
P0=.8921262;D=.0399
def get(t,ss):
    m,g=load_star(t,ss,'cache_f');return m,g
S={t:get(t,[13,27,67,94,104]) for t in(410308061,79172641)}
E0=.0532612642
for t,(m,g) in S.items():
    print(t,'T',round(m['tmag'],2),'sectors',[s['sector'] for s in g])
    q=M.measure(g,P0,E0,D);print('  on OUR ephemeris: depth %.0f +- %.0f ppm, %.1f sigma'%(q['depth_ppm'],q['err_ppm'],q['snr_red']))
    c=M.clean_masked(g,'det',P0,E0,D);T=np.concatenate([x[1] for x in c]);r=np.concatenate([x[2] for x in c]);w=1/np.concatenate([x[3] for x in c])**2
    best=[]
    for p in np.arange(.8917,.8926,1.5e-6):
        b=((T%p)/p*180).astype(int);W=np.bincount(b,w,180);A=np.bincount(b,w*r,180);k=8
        W2=np.convolve(np.r_[W,W[:k-1]],np.ones(k),'valid');A2=np.convolve(np.r_[A,A[:k-1]],np.ones(k),'valid');z=-A2/np.sqrt(W2);j=z.argmax();best.append((z[j],p,((j+k/2)/180*p)))
    best.sort(reverse=True);z,p,ph=best[0];print('  best near 0.892: P %.6f, %.1f sigma (white), phase %.4f d; mid time near BTJD 2500: %.4f'%(p,z,ph,ph+round((2500-ph)/p)*p))
    n=round((2500-E0)/P0);print('  ours near 2500: %.4f'%(E0+n*P0))
    for s in(13,27,67,94,104):
        x=[a for a in c if a[0]==s]
        if x:
            q=M.measure([a for a in g if a['sector']==s],P0,E0,D);print('    S%d on ours: %.0f +- %.0f'%(s,q['depth_ppm'],q['err_ppm']))
