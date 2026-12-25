import sys
from scan import *
import matplotlib;matplotlib.use('Agg');import matplotlib.pyplot as plt
R=pd.read_csv('ranked.csv');tc=pd.concat([pd.read_csv(f) for f in ('targ.csv','targ2.csv','targ3.csv')]).drop_duplicates('tic').set_index('tic')
J=[(131133986,37),(423084399,46),(139103312,14),(139103312,82),(295686780,63),(66521826,19),(66521826,59),(219518407,24)]
fig,ax=plt.subplots(len(J),1,figsize=(12,2.6*len(J)))
for a,(t,s) in zip(ax,J):
    x=R[R.source_id==tc.loc[t].source_id].iloc[0];T0=2457936.875-TOFF+x.t_periastron
    _,d=lc.binned(lc.get(lc.url(t,s)));n=round((d['t'].mean()-T0)/x.period);tp=T0+n*x.period;er=np.hypot(x.t_periastron_error,n*x.period_error)
    for k,c,o in (('sap','k',0),('sys','b',.0),('sml','r',.01),('lag','g',-.01),('det','orange',.02)):
        if k in d: a.plot(d['t'],d[k]+o,'.',ms=1.5,c=c,label=k)
    a.axvspan(tp-er,tp+er,color='c',alpha=.4);a.set_title(f'TIC {t} S{s} Tperi pred {tp:.3f}+-{er:.3f}',fontsize=8);a.legend(fontsize=6)
    q=np.nanpercentile(d['sap'],[1,99]);a.set_ylim(q[0]-.02,q[1]+.02)
plt.tight_layout();plt.savefig('ev.png',dpi=65)
