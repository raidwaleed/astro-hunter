import numpy as np,sys,glob,os,pandas as pd,warnings
from numpy.lib.stride_tricks import sliding_window_view as sw
from multiprocessing import Pool
warnings.filterwarnings('ignore')
H=1/48.; DUR=[3,4.5,6,8,11,15,21,30]
def grid(t,*fs):
    i=np.floor(t/H).astype(int); i0=i.min(); n=i.max()-i0+1; c=np.bincount(i-i0,minlength=n)
    out=[]
    for f in fs:
        s=np.bincount(i-i0,f,n)/np.maximum(c,1); s[c<2]=np.nan; out.append(s)
    return (i0+np.arange(n)+.5)*H,out
def fit(y,D):
    """depth of a box of D hours over a local quadratic (sides 0.75D, 7-14 h); returns depth(dimming +), coverage ok"""
    k=max(3,int(round(D*2)))/2; side=int(np.clip(1.0*D*2,16,30)); hw=int(np.ceil(k))+side
    x=np.arange(-hw,hw+1); inb=np.abs(x)<k; edge=np.abs(np.abs(x)-k)<=1.0 if D>=6 else np.zeros(len(x),bool)
    pad=np.concatenate([np.full(hw,np.nan),y,np.full(hw,np.nan)]); Y=sw(pad,2*hw+1); M=np.isfinite(Y)&~edge; Y0=np.where(M,Y,0)
    u=x/hw; A=np.c_[np.ones_like(u),u,u*u,-1.0*inb]
    M=M.astype(float); N=np.einsum('nw,wi,wj->nij',M,A,A,optimize=True); b=Y0@A
    L=(M[:,x<-k].sum(1)/(x<-k).sum()); R=(M[:,x>k].sum(1)/(x>k).sum()); C=M[:,inb].sum(1)/(inb&~edge).sum()
    ok=(L>.6)&(R>.6)&(C>.7); d=np.full(len(y),np.nan)
    if ok.any(): d[ok]=np.linalg.solve(N[ok]+1e-9*np.eye(4),b[ok][:,:,None])[:,3,0]
    return d
def run(z,inj=None):
    t=z['t']; f=z['pdc']/np.nanmedian(z['pdc']); s=z['sap']/np.nanmedian(z['sap'])
    if inj is not None: f=f*inj(t); s=s*inj(t)
    # drop cadences in the 10 min around dumps stays; clip upward flares only
    g,(y,ys)=grid(t,f-1,s-1)
    S=[];Dp=[]
    for D in DUR:
        d=fit(y,D); ok=np.isfinite(d)
        if ok.sum()<100: S.append(np.full(len(y),np.nan));Dp.append(d);continue
        n=1.4826*np.nanmedian(np.abs(d-np.nanmedian(d))); S.append(d/n);Dp.append(d)
    return g,y,ys,np.array(S),np.array(Dp)
def events(z,g,y,ys,S,Dp,top=2):
    out=[]
    for sg in (1,-1):
        Q=np.nan_to_num(sg*S,nan=-9).copy()
        for r in range(top):
            j,i=np.unravel_index(np.argmax(Q),Q.shape)
            if Q[j,i]<6: break
            D=DUR[j]; w=int(D*2)
            e=dict(sign=sg,score=Q[j,i],t0=g[i],dur=D,dep=sg*Dp[j,i]*1e6)
            a=slice(max(0,i-60),i+61)
            ds=fit(ys[a],D); e['sap']=sg*ds[i-a.start]*1e6
            # half-depths: first/second half of dip and left/right side level
            tt=np.abs(g-g[i]); inn=(tt<D/48*.8); L=(g<g[i]-D/48)&(tt<D/48+.35); R=(g>g[i]+D/48)&(tt<D/48+.35)
            e['stepL']=sg*(np.nanmean(y[L])-np.nanmean(y[inn]))*1e6; e['stepR']=sg*(np.nanmean(y[R])-np.nanmean(y[inn]))*1e6
            for k in('bkg','mx','my','px','py'):
                _,(v,)=grid(z['t'],z[k]); v=v if k!='bkg' else v/np.nanmedian(z['sap'])
                if k in('mx','my'):
                    p=grid(z['t'],z['px' if k=='mx' else 'py'])[1][0]; v=v-p
                dd=fit(v,D); e[k]=dd[i]; e[k+'_s']=dd[i]/(1.4826*np.nanmedian(np.abs(dd-np.nanmedian(dd))))
            du=z['dump']; e['dumpin']=np.min(np.abs(du-(g[i]-D/48))) if len(du) else 9; e['dumpeg']=np.min(np.abs(du-(g[i]+D/48))) if len(du) else 9
            gap=np.where(np.diff(z['t'])>.3)[0]; ed=np.concatenate([[z['t'][0],z['t'][-1]],z['t'][gap],z['t'][gap+1]]); e['edge']=np.min(np.abs(ed-g[i]))-D/48
            e['nsim']=int((np.nanmax(sg*S,0)>.6*Q[j,i]).sum()*H*24/D)
            out.append(e)
            Q[:,max(0,i-w-24):i+w+25]=-9
    return out
def one(f):
    try:
        z=dict(np.load(f)); g,y,ys,S,Dp=run(z); m=z['meta']
        b=dict(file=os.path.basename(f),tic=int(m[0]),sector=int(m[1]),cam=int(m[2]),ccd=int(m[3]),tmag=m[4],crowd=m[5],rms6=np.nanmedian(np.abs(Dp[2]))*1.48e6)
        i0=int(np.floor(g[0]/H)); 
        return [dict(b,**e) for e in events(z,g,y,ys,S,Dp)],b,(i0,np.nanmax(S[1:6],0).astype('f2'),np.nanmax(-S[1:6],0).astype('f2'))
    except Exception as e: return [],dict(file=f,err=repr(e)),None
if __name__=='__main__':
    names,out=sys.argv[1:3]
    fs=['lc/'+x.replace('_lc.fits','.npz') for x in open(names).read().split()]; fs=[f for f in fs if os.path.exists(f)]
    E=[];B=[];K={}
    with Pool(2) as p:
        for e,b,a in p.imap_unordered(one,fs,chunksize=20):
            E+=e;B.append(b)
            if a: K.setdefault((b['sector'],b['cam'],b['ccd']),[]).append((b['tic'],a))
    E=pd.DataFrame(E);B=pd.DataFrame(B); print(len(fs),len(E),'err',B.err.notna().sum() if 'err' in B else 0)
    # same-CCD / same-camera company: other stars with an excess (>4.5) within 3 h of mid-time
    fr=[];nn=[]
    for r in E.itertuples():
        c=0;n=0
        for (s,ca,cc),l in K.items():
            if s!=r.sector or ca!=r.cam: continue
            for tic,(i0,p,q) in l:
                if tic==r.tic: continue
                i=int(r.t0/H)-i0; a=(p if r.sign>0 else q)[max(0,i-6):i+7]
                if len(a) and np.isfinite(a).any(): n+=1; c+=np.nanmax(a)>4
        fr.append(c/max(n,1)); nn.append(n)
    E['cofrac']=fr;E['con']=nn
    E.to_csv(out+'_events.csv',index=False);B.to_csv(out+'_lcs.csv',index=False)
