import sys,os,glob,json
sys.path.insert(0,'/home/user/astro-hunter/swarm_tess_planets/wave6_hunt_2026_12');os.environ['NUMBA_CACHE_DIR']='nb';sys.dont_write_bytecode=True
import numpy as np,search as S,measure as M,batman
from astropy.io import fits
from scipy.optimize import least_squares
def segs(tic,col='PDCSAP_FLUX'):
    by={}
    for f in sorted(glob.glob(f'spoc/*{tic:016d}*lc.fits')):
        with fits.open(f) as h:
            s=h[0].header['SECTOR'];d=h[1].data;q=d['QUALITY']==0;fl=np.asarray(d[col],float);t=np.asarray(d['TIME'],float);ok=q&np.isfinite(fl)&np.isfinite(t)
            crowd=h[1].header.get('CROWDSAP')
        t,fl=t[ok],fl[ok]/np.nanmedian(fl[ok]);k=np.floor(t*144).astype(int);u,i=np.unique(k,return_inverse=True);n=np.bincount(i)
        g=dict(sector=s,t=np.bincount(i,t)/n,x=np.bincount(i,fl)/n,crowd=crowd)
        if s not in by or 'tess-spoc' not in f: by[s]=g
    return [by[s] for s in sorted(by)]
if __name__=='__main__':
  for a in sys.argv[1:]:
    tic,p,t0,dur,R,Ms=[float(x) for x in a.split(':')];tic=int(tic)
    for col in ('PDCSAP_FLUX','SAP_FLUX'):
        g=segs(tic,col);print(tic,col,[(x['sector'],round(x['crowd'] or 0,3)) for x in g])
        c=[x for x in (S.clean_segment(y,'x') for y in g) if x]
        t,r,e=(np.concatenate([x[k] for x in c]) for k in range(3))
        span=t[-1]-t[0];b=(0,)
        for pp in np.linspace(p-0.15*dur*p/span*20/1,p+0.15*dur*p/span*20,1201):
            for d0 in np.linspace(-.6*dur,.6*dur,13):
                x=np.abs(M.phase_d(t,pp,t0+d0))<dur/2
                if x.sum()<4: continue
                w=1/e[x]**2;z=-(r[x]*w).sum()/np.sqrt(w.sum())
                if z>b[0]: b=(z,pp,t0+d0)
        z,pp,tt=b;m=M.measure(g,pp,tt,dur,'x')
        print(' box snr',round(z,2),'P',round(pp,6),'t0',round(tt,4));print({k:(round(v,3) if isinstance(v,float) else v) for k,v in m.items()})
        cy=np.round((t-tt)/pp);ev=[]
        for k in np.unique(cy):
            x=(cy==k)&(np.abs(t-tt-k*pp)<dur/2)
            if x.sum()>2: ev.append((round(tt+k*pp,2),round(-1e6*r[x].mean()),round(1e6*e[x].mean()/x.sum()**.5)))
        print(' events',ev)
        if col[0]=='P':
            cm=M.clean_masked(g,'x',pp,tt,dur);t,r,e=(np.concatenate([x[k] for x in cm]) for k in (1,2,3))
            k=np.abs(M.phase_d(t,pp,tt))<4*dur;x=M.phase_d(t[k],pp,tt);y=r[k]+1;ee=e[k]
            aR=4.2083*pp**(2/3)*(Ms/R**3)**(1/3)
            pm=batman.TransitParams();pm.per=pp;pm.ecc=0;pm.w=90;pm.limb_dark='quadratic';pm.u=[.25,.25];pm.t0=0
            def mod(q,arf=aR):
                pm.t0=q[0];pm.rp=abs(q[1]);pm.a=q[3] if len(q)>4 else arf;pm.inc=np.degrees(np.arccos(min(1,abs(q[2])/pm.a)))
                return batman.TransitModel(pm,x,supersample_factor=5,exp_time=10/1440).light_curve(pm)+q[-1]
            best=None
            for b0 in (.1,.5,.8,.92):
                s=least_squares(lambda q:(mod(q)-y)/ee,[0,.025,b0,0],bounds=([-.1,0,0,-.01],[.1,.5,1.3,.01]))
                if best is None or s.cost<best.cost: best=s
            C=np.sqrt(np.diag(np.linalg.pinv(best.jac.T@best.jac)));flat=(((y-y.mean())/ee)**2).sum()
            print(' batman(rho fixed): rp/rs %.4f+-%.4f b %.3f+-%.3f Rp %.2f Re chi2 %.0f flat %.0f n %d'%(best.x[1],C[1],best.x[2],C[2],best.x[1]*R*109.1,2*best.cost,flat,len(y)))
            for b0 in (0,.3,.6,.8,.9,.95):
                s=least_squares(lambda q:(mod([q[0],q[1],b0,q[2]])-y)/ee,[0,.025,0]);print('   b',b0,'chi2 %.1f rp %.4f'%(2*s.cost,s.x[1]),end='')
            free=[]
            for a0 in (3,6,10,15,25,40):
                s=least_squares(lambda q:(mod(q)-y)/ee,[0,.025,.2,a0,0],bounds=([-.1,0,0,1.5,-.01],[.1,.5,1.3,200,.01]));free.append((round(2*s.cost,1),np.round(s.x,3).tolist()))
            print('\n free a/R (expected %.1f):'%aR,min(free))
