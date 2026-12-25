import numpy as np,glob,re
from astropy.io import fits
def load(tic,kind='PDCSAP_FLUX'):
    T=[];F=[];S=[];info=[]
    for f in sorted(glob.glob(f'lc/*{tic}*_lc.fits')):
        h=fits.open(f); d=h[1].data; s=h[0].header['SECTOR']; g=(d['QUALITY']&0b1010111111)==0; t,x=d['TIME'][g].astype(float),d[kind][g].astype(float); k=np.isfinite(t+x);t,x=t[k],x[k]
        info.append((s,round(h[1].header['CROWDSAP'],3),round(h[1].header['FLFRCSAP'],3)))
        x/=np.median(x)
        # detrend 1.0 d running median by chunks
        o=np.zeros_like(x)
        for seg in np.split(np.arange(len(t)),np.where(np.diff(t)>.3)[0]+1):
            if len(seg)<200: o[seg]=np.nan;continue
            tt=t[seg]; e=np.arange(tt[0],tt[-1]+.8,.8); n=max(1,int(round((tt[-1]-tt[0])/.8))); ix=np.minimum(((tt-tt[0])/(tt[-1]-tt[0]+1e-9)*n).astype(int),n-1)
            c=[tt[ix==i].mean() for i in range(n)]; m=[np.median(x[seg][ix==i]) for i in range(n)]; o[seg]=np.interp(tt,c,m)
        y=x/o; sd=1.4826*np.nanmedian(abs(y-1)); k=np.isfinite(y)&(y<1+4*sd)&(y>1-6*sd); T.append(t[k]);F.append(y[k]);S.append(np.full(k.sum(),s))
    return np.concatenate(T),np.concatenate(F),np.concatenate(S),info
def harm(t,y,P,T0,mask): 
    M=lambda t:np.c_[np.ones(len(t)),*[f(2*np.pi*k*(t-T0)/P) for k in(1,2) for f in(np.cos,np.sin)]]
    c=np.linalg.lstsq(M(t[mask]),y[mask],rcond=None)[0]; r=y[mask]-M(t[mask])@c; e=np.sqrt(np.diag(np.linalg.inv(M(t[mask]).T@M(t[mask]))))*r.std(); return c,e,y-M(t)@c
if __name__=='__main__':
    for tic,P0 in((275414495,.2700688),(138440897,.2608473),(162583323,.249079)):
        t,y,s,info=load(tic); print('\n####',tic,info,len(t))
        # blind BLS-type fold search 0.05-0.6 d, 11-min box, on sectors: harmonics removed at each P
        fr=np.arange(1/.6,1/.08,0.1/(27*4)/1) ; best=[]
        s1=s==s[0]; tt,yy=t[s1],y[s1]; b=max(1,int(round(4/1440/np.median(np.diff(tt))))) ; n=len(tt)//b*b; tb,yb=tt[:n].reshape(-1,b).mean(1),yy[:n].reshape(-1,b).mean(1); sd=yb.std()
        st=[]
        for f in fr:
            ph=(tb*f)%1; nb=int(round(1/f*1440/5)); i=(ph*nb).astype(int); c=np.bincount(i,minlength=nb);m=np.bincount(i,yb,minlength=nb)/np.maximum(c,1); m2=(m+np.roll(m,1))/2;n2=c+np.roll(c,1); st.append(((np.median(m)-m2)*np.sqrt(n2)/sd)[c>0].max())
        st=np.array(st);o=st.argsort()[::-1][:4]; print('one-sector blind 0.08-0.6 d box SNR:',[(round(1/fr[i],5),round(st[i],1)) for i in o])
        # refine P,T0 with trapezoid-ish box 
        W=11/1440.; bst=(0,)
        for P in np.linspace(P0*(1-3e-5),P0*(1+3e-5),241):
            ph=(t/P)%1; nb=200; i=(ph*nb).astype(int); c=np.bincount(i,minlength=nb); m=np.bincount(i,y-1,minlength=nb)
            k=int(round(W/P*nb)); cs=sum(np.roll(c,-j) for j in range(k)); ms=sum(np.roll(m,-j) for j in range(k)); q=-ms/np.sqrt(cs)/y.std(); j=q.argmax()
            if q[j]>bst[0]: bst=(q[j],P,((j+k/2)/nb)*P)
        q,P,T0=bst; T0+=P*np.floor((np.median(t)-T0)/P)
        ph=((t-T0)/P+.5)%1-.5; mask=(abs(ph)*P*1440>9)&(abs(abs(ph)-.5)*P*1440>9)
        c,e,r=harm(t,y,P,T0,mask)
        # centre
        w=abs(ph)*P*1440<9; sh=np.linspace(-5,5,41); dd=[-(r[abs(ph*P*1440-x)<4]).mean() for x in sh]; x0=sh[np.argmax(dd)]; x0=np.sum(sh*np.array(dd)**8)/np.sum(np.array(dd)**8); T0+=x0/1440; ph=((t-T0)/P+.5)%1-.5
        c,e,r=harm(t,y,P,T0,mask); print('P %.7f T0 BTJD %.5f'%(P,T0),'box SNR',round(q,1)); print('ppt cos1 sin1 cos2 sin2',np.round(c[1:]*1e3,2),'+-',np.round(e[1:]*1e3,2))
        x=ph*P*1440; sec=(((t-T0)/P)%1-.5)*P*1440
        def dep(x,sel=slice(None),h=4): z=r[sel][abs(x[sel])<h]; return -z.mean()*1e3,z.std()/len(z)**.5*1e3
        print('prim %.2f+-%.2f ppt  sec %.2f+-%.2f'%(*dep(x),*dep(sec)),' per sector',{int(q):(round(dep(x,s==q)[0],1),round(dep(x,s==q)[1],1),round(dep(sec,s==q)[0],1)) for q in np.unique(s)})
        cyc=np.floor((t-T0)/P+.5).astype(int); print('odd/even',*[np.round(dep(x,cyc%2==k),2) for k in(0,1)])
        # null: same box at 60 other phases
        z=[];
        for q in np.linspace(.08,.42,18).tolist()+np.linspace(.58,.92,18).tolist(): u=(((t-T0)/P-q+.5)%1-.5)*P*1440; z.append(dep(u)[0])
        print('null phases depth sd %.2f max %.2f min %.2f'%(np.std(z),max(z),min(z)))
        for nm,X in(('prim',x),('sec',sec)): print(nm,[(int(a),round(-r[abs(X-a)<.75].mean()*1e3,1)) for a in range(-12,13,2)])
