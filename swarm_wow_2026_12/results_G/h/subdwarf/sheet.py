import sys,numpy as np,pandas as pd;a=sys.argv[1:];sys.argv=['x','0','1','1']
import search as S,matplotlib;matplotlib.use('Agg');import matplotlib.pyplot as plt
def sheet(L,out,nb=80):
    n=len(L);fig,ax=plt.subplots(-(-n//6),6,figsize=(17,2.4*-(-n//6)),squeeze=False)
    for x,(t,P) in zip(ax.flat,L):
        tt,y,sec,m=S.load(f'lc/{int(t):016d}.npz')
        for s,c in zip(np.unique(sec),'kbrg'):
            g=sec==s;i=((((tt[g]-tt[g][0])/P)%1)*nb).astype(int);yy=y[g]/np.median(y[g]);p=np.array([np.median(yy[i==j]) if (i==j).sum()>1 else np.nan for j in range(nb)])
            sh=np.nanargmin(p);x.plot((np.arange(nb)-sh)%nb/nb+0,p,c+'.',ms=3)
        x.set_title(f'{t} P={P:.4f} cr={np.nanmin(m[:,1]):.2f}',fontsize=8);x.tick_params(labelsize=6)
    fig.tight_layout();fig.savefig(out,dpi=65)
if __name__=='__main__':sheet([(int(q.split(',')[0]),float(q.split(',')[1])) for q in a[1:]],a[0])
