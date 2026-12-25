import sys,os; os.environ['WOW_WORK']='/tmp/claude-0/s/189038049182/scratchpad/wow'
sys.path.insert(0,'/home/user/astro-hunter/swarm_wow_2026_12'); from tools import *
from astropy.io import fits
from astropy.wcs import WCS
import warnings; warnings.filterwarnings('ignore')
from scipy.special import erf
for k,ra,de,secs in [z for z in [('L1',194.75461,-56.16373,[(11,1607.948,.08),(37,2320.553,.08),(100,4081.113,.08),(101,4123.032,.08)]),('L2',191.841854,-32.139301,[(64,3050.029,.12)])] if z[0]==sys.argv[1]]:
    g=gaia(f"select source_id,ra,dec,phot_g_mean_mag as g,phot_rp_mean_mag as rp,bp_rp from gaiadr4.gaia_source where contains(point('ICRS',ra,dec),circle('ICRS',{ra},{de},0.055))=1 and phot_rp_mean_mag<17.5",big=True)
    g['T']=g.rp+0.0; g['d']=np.hypot((g.ra-ra)*np.cos(np.radians(de)),g.dec-de)*3600
    print(k); print(g.sort_values('d').head(6)[['g','rp','d']].round(2).to_string())
    print(' brightest within 90":',g[g.d<90].sort_values('rp').head(3)[['rp','d']].round(1).values.tolist())
    tgt=g.d.values.argmin()
    for s,t0,w in secs:
        h=fits.open(f'raw/{k}_{s}.fits'); d=h[1].data; t=d['TIME'];F=d['FLUX'].astype(float)
        ok=np.isfinite(t)&(d['QUALITY']==0)&np.isfinite(F).all((1,2)); t,F=t[ok],F[ok]
        x,y=WCS(h[2].header).all_world2pix(g.ra,g.dec,0)
        m=abs(t-t0)<1.1
        yy,xx=np.mgrid[:13,:13]
        def P(a,b,sg): 
            e=lambda u,c:(erf((u+.5-c)/sg/1.4142)-erf((u-.5-c)/sg/1.4142))/2
            return e(xx,a)*e(yy,b)
        fl=10**(-.4*(g['T'].values-20.44)); med=np.median(F[m],0); best=None
        for dx in np.arange(-.6,.61,.1):
          for dy in np.arange(-.6,.61,.1):
            for sg in (.7,.85,1.):
                M=sum(f*P(a+dx,b+dy,sg) for f,a,b in zip(fl,x,y) if -3<a<16 and -3<b<16)
                A=np.c_[M.ravel(),np.ones(169),xx.ravel()-6,yy.ravel()-6]; c,*_=np.linalg.lstsq(A,med.ravel(),rcond=None)
                r=((A@c-med.ravel())**2).sum()
                if best is None or r<best[0]: best=(r,dx,dy,sg,c)
        r,dx,dy,sg,c=best; tp=P(x[tgt]+dx,y[tgt]+dy,sg)
        # per-cadence amplitude of target PSF after per-pixel linear-quadratic baseline and common background
        o=m&(abs(t-t0)>w+.06); T1=t[m]-t0
        base=np.array([np.polyval(np.polyfit(t[o]-t0,F[o][:,a,b],2),T1) for a in range(13) for b in range(13)]).T
        R=F[m].reshape(-1,169)-base
        A=np.c_[tp.ravel(),np.ones(169),xx.ravel()-6,yy.ravel()-6]; amp=np.linalg.lstsq(A,R.T,rcond=None)[0][0]
        ref=c[0]*fl[tgt]; inn=abs(T1)<w*.75; oo=abs(T1)>w+.06; dt=np.median(np.diff(t)); sc=amp[oo].std()/ref
        tf=(tp*ref)[5:8,5:8].sum()/ (med[5:8,5:8]-c[1]).sum()
        print(f'  S{s} target flux {ref:.0f} e/s (scale {c[0]:.2f}, off {dx:.1f},{dy:.1f}, sg {sg}); target share of 3x3 {tf:.2f}; depth {-100*amp[inn].mean()/ref:.2f} +- {100*sc/np.sqrt(max(1,inn.sum()*dt*48)):.2f} %')
        n=[]
        for q in np.arange(-.9,.9,.1):
            z=abs(T1-q)<w*.75
            if abs(q)>2*w and z.sum()>3: n.append(-100*amp[z].mean()/ref)
        print('     shifted boxes min/max %.2f %.2f'%(min(n),max(n)))
