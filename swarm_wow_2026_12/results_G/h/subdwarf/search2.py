# BLS 1-13 d, brightest first, true and flipped flux, <=3 sectors
import sys;part=int(sys.argv[1]);maxt=float(sys.argv[2]);sys.argv=['x','0','1','1']
import search as S,numpy as np,pandas as pd,time,glob,os
from scipy.ndimage import median_filter
r=pd.concat([pd.read_pickle(f) for f in glob.glob('res1/r?.pkl')]).drop_duplicates('tic').sort_values('sb')
r=r[r.sb<.03];r=r.iloc[part::2]
P1=S.P1;du=[2,3,5,8];R=[];t0=time.time()
def one(a):
    t,y,sec,m=S.load(f'lc/{a.tic:016d}.npz');out=dict(tic=a.tic);U={}
    ss=np.unique(sec);ss=ss[[0,-1]] if len(ss)>1 else ss
    ch={1:[],-1:[]}
    for s in ss:
        g=sec==s;tt=t[g];yh=y[g]/np.median(y[g])-1
        if len(tt)<1500:continue
        if a.ps>25 and a.p_ps<1:
            nb=int(min(100,max(20,a.p_ps*360)));b=((((tt-tt[0])/a.p_ps)%1)*nb).astype(int)
            yh=yh-np.array([np.median(yh[b==u]) if (b==u).sum()>3 else 0 for u in range(nb)])[b]
        i=np.floor((tt-tt[0])*180).astype(int);n=np.bincount(i);ok=n>0;tb=np.bincount(i,tt)[ok]/n[ok];yb=np.bincount(i,yh)[ok]/n[ok]
        yb=yb-median_filter(yb,91,mode='nearest');sb=S.mad(yb)
        gap=np.where(np.diff(tb)>.25)[0];e=np.r_[tb[0],tb[gap],tb[gap+1],tb[-1]];g=np.min(np.abs(tb[:,None]-e[None]),1)>.12
        tb,yb=tb[g],yb[g]
        if len(tb)<700:continue
        for sg in(1,-1):
            z=np.clip(sg*yb,-12*sb,4*sb);w=np.full(len(tb),1/sb**2)
            sn,_,_=S.bls(tb-tb[0],z,w,P1,8/1440,du);ch[sg].append(sn);j=sn.argmax()
            if len(ch[sg])==1:
                _,ph,bd=S.bls(tb-tb[0],z,w,P1[j:j+1],8/1440,du);xx=((tb-tb[0])/P1[j]-ph[0]+.5)%1-.5;inn=np.abs(xx*P1[j])<bd[0]*4/1440
                ev=np.round((tb[inn]-tb[0])/P1[j]-ph[0]);dep=[-z[inn][ev==q].mean() for q in np.unique(ev)]
                U[sg]=dict(sn=sn[j],P=P1[j],t0=tb[0]+ph[0]*P1[j],dur=bd[0]*8,dep=-z[inn].mean(),nev=len(dep),mindep=min(dep),maxdep=max(dep),sb=sb)
    if not U:return None
    for sg in(1,-1):
        u=U[sg]
        if len(ch[sg])==2:sm=(ch[sg][0]**2+ch[sg][1]**2)**.5;j=sm.argmax();u.update(sj=sm[j],Pj=P1[j],s1=ch[sg][0][j],s2=ch[sg][1][j])
        out.update({('r_' if sg>0 else 'n_')+k:v for k,v in u.items()})
    return out
for k,a in enumerate(r.itertuples()):
    try:o=one(a)
    except Exception as e:print('ERR',a.tic,repr(e)[:100]);o=None
    if o:R.append(o)
    if k%100==0:pd.DataFrame(R).to_pickle(f'bls{part}.pkl');print(k,len(r),int(time.time()-t0),a.sb,flush=True)
    if time.time()-t0>maxt:break
pd.DataFrame(R).to_pickle(f'bls{part}.pkl');print('END',k)
