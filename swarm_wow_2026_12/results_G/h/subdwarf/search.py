# per star: (a) summed-harmonic periodogram 1h-2d, fold & shape; (b) BLS 1-13 d + 1h-1d around FFT peaks; (c) single dips. sign=-1 flips
import sys,glob,os,ctypes,time,numpy as np,pandas as pd
from numpy.ctypeslib import ndpointer as nd
from scipy.ndimage import median_filter
part,sign,maxt=int(sys.argv[1]),int(sys.argv[2]),float(sys.argv[3])
L=ctypes.CDLL('./bls.so')
def bls(t,y,w,P,db,du):
    n,p=len(t),len(P);sn=np.empty(p,'f4');ph=np.empty(p,'f4');bd=np.empty(p,'i4')
    t=np.ascontiguousarray(t,'f8');y=np.ascontiguousarray(y,'f4');w=np.ascontiguousarray(w,'f4');P=np.ascontiguousarray(P,'f8');du=np.array(du,'i4')
    v=lambda a:a.ctypes.data_as(ctypes.c_void_p)
    L.bls(ctypes.c_int(n),v(t),v(y),v(w),ctypes.c_int(p),v(P),ctypes.c_double(db),ctypes.c_int(len(du)),v(du),v(sn),v(ph),v(bd));return sn,ph,bd
FG=np.arange(0.5,24,1/27/8)  # c/d
P1=np.exp(np.arange(np.log(1.0),np.log(13.),3.0e-4))
def mad(x):return 1.4826*np.median(np.abs(x-np.median(x)))+1e-9
def load(f):
    z=np.load(f);t=z['t0']+np.cumsum(z['k'])*10/86400.;return t,z['y'].astype('f8'),z['sec'],z['m']
def one(f):
    t,y,sec,m=load(f);r={'tic':int(os.path.basename(f)[:-4])}
    PS=np.zeros(len(FG));used=0;S=[]
    for s in np.unique(sec):
        g=sec==s;tt,yy=t[g],y[g]
        if len(tt)<1500:continue
        yy=yy/np.median(yy)-1
        if sign<0:yy=-yy
        # long trend: 1-day-knot binned interpolation, robust
        kn=np.floor((tt-tt[0])/1.0).astype(int);tr=[];tk=[]
        for k in np.unique(kn):
            q=kn==k
            if q.sum()>60:tk.append(tt[q].mean());tr.append(np.median(yy[q]))
        if len(tk)<4:continue
        yh=yy-np.interp(tt,tk,tr)
        sg=mad(yh);yc=np.clip(yh,-1.0,6*sg)
        i=np.round((tt-tt[0])*360).astype(int);N=1<<17;a=np.zeros(N);a[i]=np.clip(yc,-15*sg,6*sg)
        F=np.fft.rfft(a);pw=np.abs(F)**2;fr=np.arange(len(pw))*360/N
        lo=(fr>.4)&(fr<175)
        # local whitening
        nb=np.interp(fr,*(lambda b:(b[0],b[1]))(((np.arange(60)+.5)*3,np.array([np.median(pw[(fr>=3*k)&(fr<3*k+3)])/0.693 for k in range(60)]))))
        pn=np.minimum(pw/nb,60*np.ones_like(pw))
        h=np.zeros((4,len(FG)))
        c=np.zeros(len(FG))
        for k in range(1,9):
            c=c+np.where(FG*k<175,np.interp(FG*k,fr,pn),0)
            if k in(1,2,4,8):h[int(np.log2(k))]=(c-k)/np.sqrt(k)
        PS+=h.max(0);used+=1;S.append((s,tt,yh,sg))
    if not used:return None
    r['nsec']=used;r['sg']=np.median([x[3] for x in S])
    r['crowd']=np.nanmin(m[:,1]);r['tmag']=m[0,3]
    k=PS.argmax();r['ps']=PS[k]/used
    # refine: on each of f, f/2 , 2f do local BLS on first sector + harmonic amplitudes
    best=None;q=S[0]
    for mul in(1,.5,1/3.,2):
        f0=FG[k]*mul
        if f0<.3 or f0>30:continue
        P=1/np.arange(f0-.04,f0+.04,.0015)
        s0=np.zeros(len(P));keep=None
        sn,ph,bd=bls(q[1]-q[1][0],np.clip(q[2],-1,5*q[3])-np.median(q[2]),np.full(len(q[1]),1/q[3]**2),P,4/1440,[2,3,5,8,12])
        # score is dip significance above half-cycle smooth: evaluated later by fold
        j=sn.argmax()
        if best is None or sn[j]>best[0]*1.08:best=(sn[j],P[j],ph[j],bd[j])
    r['p_ps']=best[1]
    # fold sector 0 at best period; harmonics(2) model subtraction then dip
    P=best[1];x=((q[1]-q[1][0])/P)%1;A=np.column_stack([np.ones(len(x))]+[g(2*np.pi*n*x) for n in(1,2) for g in(np.sin,np.cos)])
    co=np.linalg.lstsq(A,np.clip(q[2],-1,5*q[3]),rcond=None)[0];r['a1']=np.hypot(*co[1:3]);r['a2']=np.hypot(*co[3:5]);r['ea']=q[3]*np.sqrt(2/len(x))
    nb=int(min(100,max(20,P*360)));b=(x*nb).astype(int);cnt=np.bincount(b,minlength=nb);mm=np.array([np.median(q[2][b==u]) if cnt[u]>3 else np.nan for u in range(nb)]);md=np.nanmedian(mm)
    r['dip']=md-np.nanmin(mm);r['bump']=np.nanmax(mm)-md;r['esc']=q[3]/np.sqrt(max(1,np.median(cnt)))*1.25
    # residual series: remove binned short-period fold then 0.5 d median; BLS 1-13 d and dips
    CH=[];D=[]
    for s,tt,yh,sg in S:
        yr=yh.copy()
        if r['ps']>25 and P<1:
            x=((tt-tt[0])/P)%1;bb=(x*nb).astype(int);mb=np.array([np.median(yh[bb==u]) if (bb==u).sum()>3 else 0 for u in range(nb)]);yr=yh-mb[bb]
        i=np.floor((tt-tt[0])*180).astype(int);n=np.bincount(i);ok=n>0;tb=np.bincount(i,tt)[ok]/n[ok];yb=np.bincount(i,yr)[ok]/n[ok]
        yb=yb-median_filter(yb,91,mode='nearest');sb=mad(yb)
        # mask flares and edges near gaps
        gap=np.where(np.diff(tb)>.25)[0];e=np.r_[tb[0],tb[gap],tb[gap+1],tb[-1]];ed=np.min(np.abs(tb[:,None]-e[None]),1)
        g=(yb<4*sb)&(ed>.12);tb,yb=tb[g],yb[g]
        if len(tb)<700:continue
        sn,ph,bd=bls(tb-tb[0],np.maximum(yb,-12*sb),np.full(len(tb),1/sb**2),P1,8/1440,[2,3,5,8])
        CH.append(sn);
        z2=(yb[:-1]+yb[1:]+0)/np.sqrt(2)/sb;D.append((z2.min(),tb[z2.argmin()],yb[z2.argmin()],s,(z2<-7).sum()))
        if len(CH)==1:
            j=sn.argmax();_,ph1,bd1=bls(tb-tb[0],np.maximum(yb,-12*sb),np.full(len(tb),1/sb**2),P1[j:j+1],8/1440,[2,3,5,8]);ph[j]=ph1[0];bd[j]=bd1[0];r.update(b1=sn[j],bp=P1[j],bph=(ph[j]*P1[j]+tb[0]),bd=bd[j]*8,bbase=np.percentile(sn,90),sb=sb)
            xx=((tb-tb[0])/P1[j]-ph[j]+.5)%1-.5;inn=np.abs(xx*P1[j])<bd[j]*4/1440;r['bdep']=-yb[inn].mean();r['nev']=len(np.unique(np.round((tb[inn]-tb[0])/P1[j]-ph[j])));mi=yb[inn].min() if inn.any() else 0
    if D:
        d=min(D);r.update(dz=d[0],dt=d[1],ddep=d[2],ds=d[3],dn=sum(q[4] for q in D))
        r['bs']=max(c.max() for c in CH);r['bmean']=np.mean([c/np.percentile(c,90) for c in CH],0).max()
        # common period across sectors
        sm=np.sum([c-np.percentile(c,75) for c in CH],0)/np.sqrt(len(CH));r['bcom']=sm.max();r['bcomP']=P1[sm.argmax()]
    return r
if __name__=='__main__':
    t0=time.time();o=f'res/{"n" if sign<0 else "r"}{part}.pkl';os.makedirs('res',exist_ok=True)
    R=pd.read_pickle(o).to_dict('records') if os.path.exists(o) else [];done={r['tic'] for r in R}
    fs=[f for i,f in enumerate(sorted(glob.glob('lc/*.npz'))) if int(os.path.basename(f)[:-4])%2==part and int(os.path.basename(f)[:-4]) not in done]
    if maxt<0:fs=fs[:int(-maxt)];maxt=1e9
    n=0
    for f in fs:
        try:r=one(f)
        except Exception as e:print('ERR',f,repr(e)[:200],flush=True);r=None
        if r:R.append(r)
        n+=1
        if n%200==0:pd.DataFrame(R).to_pickle(o);print(n,len(fs),int(time.time()-t0),flush=True)
        if time.time()-t0>maxt:break
    pd.DataFrame(R).to_pickle(o);print('END',n,len(fs),len(R),int(time.time()-t0),flush=True)
