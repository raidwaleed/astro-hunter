from scan import *
import zipfile,io
from astropy.io import fits;from astropy.wcs import WCS
R=pd.read_csv('ranked.csv');tc=pd.concat([pd.read_csv(f) for f in ('targ.csv','targ2.csv','targ3.csv')]).drop_duplicates('tic').set_index('tic')
POS={int(l.split()[0]):(float(l.split()[-2]),float(l.split()[-1])) for l in open('tic_ids.txt')}
def work(t):
    x=R[R.source_id==tc.loc[t].source_id].iloc[0];ra,dec=POS[t];out=[f'## TIC {t} {ra} {dec} P {x.period} +- {x.period_error} e {x.eccentricity}+-{x.eccentricity_error} Tp {x.t_periastron}+-{x.t_periastron_error} K {x.k1} fm {x.fm:.3f} rp {x.rp:.1f}']
    sec=sectors(ra,dec);m,g=lc.load_star(t,sec,cache='lcfull');p=prep(g);T0=2457936.875-TOFF+x.t_periastron
    cov=[]
    for s,tt,f,sg in p:
        n=round((tt.mean()-T0)/x.period);tp=T0+n*x.period
        for nn in (n-1,n,n+1):
            tp=T0+nn*x.period
            if tt[0]+.5<tp<tt[-1]-.5:
                dts=np.linspace(-.05*x.period,.05*x.period,201);v=[fit([(s,tt,f,sg)],x.period,x.eccentricity,tp+q) for q in dts];c0=v[0][0]
                k=int(np.argmin([q[1] for q in v]));c=v[k][2];b=basis(np.linspace(tp-x.period/4,tp+x.period/4,800),x.period,x.eccentricity,tp)@c
                er=np.hypot(x.t_periastron_error,nn*x.period_error)
                w=np.abs(tt-tp)<.06*x.period;cov.append(s)
                out.append(f' S{s} N={nn} Tp_pred {tp:.3f}+-{er:.3f} best dT {dts[k]:+.3f} d; chi2 {c0:.0f}->{v[k][1]:.0f} n={len(tt)}; coeffs ppm {np.round(c*1e6)}; raw ptp near {np.ptp(f[w])*1e6:.0f} ppm; om {np.degrees(np.arctan2(-c[2],c[1]))/2%180:.0f} vs {x.arg_periastron%180:.0f}')
    out.append(f' sectors {sec}, with data {[q["sector"] for q in g]}, passages {cov}')
    # pixels
    try:
        s=cov[0];z=requests.get('https://mast.stsci.edu/tesscut/api/v0.1/astrocut',params=dict(ra=ra,dec=dec,x=13,y=13,sector=s),timeout=100)
        zz=zipfile.ZipFile(io.BytesIO(z.content));h=fits.open(io.BytesIO(zz.read(zz.namelist()[0])));d=h[1].data
        ok=(d['QUALITY']==0)&np.isfinite(d['TIME']);tt=d['TIME'][ok];F=d['FLUX'][ok].astype(float);F=F-np.nanpercentile(F.reshape(len(F),-1),10,axis=1)[:,None,None]
        n=round((np.mean(tt)-T0)/x.period);
        tp=min([T0+k*x.period for k in (n-1,n,n+1)],key=lambda q:0 if tt[0]<q<tt[-1] else 9e9)
        W=0.012*x.period if x.eccentricity>.7 else .025*x.period
        a=np.abs(tt-tp)<W;o=(np.abs(tt-tp)>3*W)&(np.abs(tt-tp)<6*W)
        D=np.nanmean(F[a],0)-np.nanmean(F[o],0);M=np.nanmean(F[o],0);w=WCS(h[2].header);px,py=w.all_world2pix(ra,dec,0)
        yy,xx=np.mgrid[:13,:13];q=np.hypot(xx-px,yy-py)<4;cen=lambda I:(round(float((I*xx)[q].sum()/I[q].sum()),2),round(float((I*yy)[q].sum()/I[q].sum()),2))
        out.append(f' pixels S{s}: target ({px:.2f},{py:.2f}) mean-image cen {cen(M)} pulse-diff cen {cen(D)} diff/mean {D[q].sum()/M[q].sum()*1e6:.0f} ppm n_in {a.sum()}')
    except Exception as e: out.append(' pixel check FAILED '+repr(e)[:150])
    return '\n'.join(out)
for t in (158406087,139103312,131133986,27529113,66521826,175146262): 
    try: print(work(t),flush=True)
    except Exception as e: print(t,'ERR',repr(e)[:200],flush=True)
