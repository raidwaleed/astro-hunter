"""Plot one signal: phase fold, odd/even, per sector, 2 apertures, periodogram aliases."""
import sys,numpy as np,pandas as pd,matplotlib;matplotlib.use('Agg');import matplotlib.pyplot as plt
import measure as M, search as S
from lc import load_star
def main(tic,p,t0,dur,out,cache='cache'):
    m,segs=load_star(tic,[],cache)
    f,ax=plt.subplots(2,3,figsize=(17,9));c=M.clean_masked(segs,'det',p,t0,dur)
    t,r,e=(np.concatenate([x[k] for x in c]) for k in (1,2,3))
    def fold(a,t,r,e,P,T,w,off=0,**k):
        x=M.phase_d(t,P,T)*24;b=np.arange(-w,w+1e-9,dur*24/6);i=np.digitize(x,b);
        X=[];Y=[];E=[]
        for j in range(1,len(b)):
            q=i==j
            if q.sum()>2:v,ev=M.wmean(r[q],1/e[q]**2);X.append(x[q].mean());Y.append(v*1e6+off);E.append(ev*1e6)
        a.errorbar(X,Y,E,fmt='o',ms=4,**k);return np.array(Y)
    w=dur*24*4
    fold(ax[0,0],t,r,e,p,t0,w);ax[0,0].set_title(f'TIC {tic} P={p:.5f} all')
    s=3*M.box(t,r,e,p,t0,dur)[0]*1e6
    fold(ax[0,1],t,r,e,2*p,t0,w,label='odd');fold(ax[0,1],t,r,e,2*p,t0+p,w,s,label='even');ax[0,1].legend()
    for i,(sec,a,b,cc) in enumerate(c):fold(ax[0,2],a,b,cc,p,t0,w/1.5,i*s,label=f'S{sec}')
    ax[0,2].legend(fontsize=7)
    for col,o in(('sml',0),('lag',s)):
        q=M.clean_masked(segs,col,p,t0,dur);a,b,cc=(np.concatenate([x[k] for x in q]) for k in(1,2,3));fold(ax[1,0],a,b,cc,p,t0,w,o,label=col)
    ax[1,0].legend()
    x=M.phase_d(t,p,t0)/p;b=np.linspace(-.5,.5,101);i=np.digitize(x,b);ax[1,1].plot([x[i==j].mean() for j in range(1,101)],[1e6*np.average(r[i==j],weights=1/e[i==j]**2) for j in range(1,101)],'.-');ax[1,1].set_title('full phase')
    for sec,a,b,cc in c[-1:]:
        ax[1,2].plot(a,b*1e6,'k.',ms=2)
        for n in range(int((a[0]-t0)/p),int((a[-1]-t0)/p)+2):ax[1,2].axvline(t0+n*p,color='r',alpha=.4)
        ax[1,2].set_xlim(a[0],a[-1]);ax[1,2].set_title(f'S{sec}')
    plt.tight_layout();plt.savefig(out,dpi=65);plt.close()
    d0=M.box(t,r,e,p,t0,dur)
    print(tic,'aliases S/N: ',{n:round(M.box(t,r,e,p*k,t0+h*p,dur)[0]/M.box(t,r,e,p*k,t0+h*p,dur)[1],1) for n,k,h in(('P',1,0),('P/2',.5,0),('2P',2,0),('2P+',2,1),('3P',3,0),('3P+1',3,1),('3P+2',3,2),('P/3',1/3,0))})
if __name__=='__main__':
    d=pd.read_pickle('vet.jsonl.pkl').set_index('tic')
    for x in map(int,sys.argv[1:]):
        q=d.loc[x];main(x,q.p,q.t0,q.dur,f'pl_{x}.png')
