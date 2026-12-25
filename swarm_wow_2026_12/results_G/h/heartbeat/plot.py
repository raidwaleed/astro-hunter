import sys
from scan import *
import matplotlib;matplotlib.use('Agg');import matplotlib.pyplot as plt
R=pd.read_csv('ranked.csv')
tc=pd.concat([pd.read_csv(f) for f in ('targ.csv','targ2.csv','targ3.csv')]).drop_duplicates('tic').set_index('tic')
ts=[int(x) for x in sys.argv[2:]];fig,ax=plt.subplots(len(ts),1,figsize=(13,2.7*len(ts)))
ax=np.atleast_1d(ax)
for a,t in zip(ax,ts):
    r=tc.loc[t];x=R[R.source_id==r.source_id].iloc[0]
    sec=sectors(x.ra,x.dec);m,g=load(t,sec,16);p=prep(g)
    T0=2457936.875-TOFF+x.t_periastron
    c0,c1,c,n,mods=fit(p,x.period,x.eccentricity,T0,full=True)
    for s,tt,y,b,sg in mods:
        ph=((tt-T0)/x.period+.5)%1-.5;a.plot(ph,1e6*y,'.',ms=3,label=str(s));a.plot(ph,1e6*b@c,'k.',ms=1)
    a.set_title(f"TIC {t} DR4 {x.source_id} P={x.period:.3f} e={x.eccentricity:.3f} K={x.k1:.1f} fm={x.fm:.3f} M1~{x.M1:.1f} R1~{x.R1:.1f} M2min={x.M2:.2f} G={x.g:.1f} MG={x.MG:.1f} col={x.bp_rp:.2f} red={1-c1/c0:.2f}",fontsize=8);a.legend(fontsize=5,ncol=2)
plt.tight_layout();plt.savefig(sys.argv[1],dpi=65)
