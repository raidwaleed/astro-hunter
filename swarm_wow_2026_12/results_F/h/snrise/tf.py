# template fit: each frame's difference = plane bkg + SN PSF + pointing gradients (1st,2nd order) + SVD spatial modes of pre-window
import sys;import matplotlib;matplotlib.use('Agg');import matplotlib.pyplot as plt
from phot import *
from scipy.ndimage import sobel
def run(nm,s,r0,r1,pos=None,K=3,rad=7,order=2,sig=0.8):
    z=np.load(f'cubes/{nm}_s{s}.npz');t=z['t']-1000;f=np.nan_to_num(z['f'].astype(float));x,y=float(z['x']),float(z['y'])
    pre=(t>r0)&(t<r1);ref=np.median(f[pre],axis=0);d=f-ref;yy,xx=np.mgrid[:21,:21]
    gy,gx=np.gradient(ref);gyy,gxy=np.gradient(gy);_,gxx=np.gradient(gx)
    def one(cx,cy):
        R=np.hypot(xx-cx,yy-cy);m=(R<rad)&(xx>0)&(yy>0)&(xx<20)&(yy<20)
        # integrate gaussian in pixel
        from scipy.special import erf
        e=lambda u,c:.5*(erf((u-c+.5)/sig/2**.5)-erf((u-c-.5)/sig/2**.5))
        P=e(xx,cx)*e(yy,cy);B=[P,np.ones_like(P),(xx-cx)/5,(yy-cy)/5,((xx-cx)/5)**2,((yy-cy)/5)**2,(xx-cx)*(yy-cy)/25]
        if order>=1:B+=[gx/30,gy/30]
        if order>=2:B+=[gxx/30,gyy/30,gxy/30]
        n0=len(B)
        A=np.array([b[m] for b in B]).T
        w=1/np.sqrt(ref[m]+20+0*ref[m]);w=1/np.sqrt(np.clip(ref[m],30,None)*1+ (0.02*np.clip(ref[m]-np.median(ref),0,None))**2)
        if K:
            D=d[pre][:,m];c=np.linalg.lstsq(A[:,1:]*w[:,None],(D*w).T,rcond=None)[0];res=D-(A[:,1:]@c).T
            U,S,V=np.linalg.svd(res*w,full_matrices=False);A=np.c_[A,V[:K].T/w[:,None]*5]
        C,rr,_,_=np.linalg.lstsq(A*w[:,None],(d[:,m]*w).T,rcond=None)
        r=((d[:,m]*w).T-(A*w[:,None])@C);chi=(r**2).mean(0)
        return C[0],chi,C[7:9] if order else None
    P=pos or (x,y);return (t,)+one(*P)+((x,y),ref,d)
if __name__=='__main__':
    nm,s,r0,r1,a0,a1=sys.argv[1],sys.argv[2],*map(float,sys.argv[3:7]);yl=float(sys.argv[7])
    fig,ax=plt.subplots(4,1,figsize=(16,17),sharex=True);out={}
    b=lambda t,v:pd.Series(v).groupby(np.floor(t*6)/6).median()
    for i,(K,rad,o) in enumerate([(0,5,1),(0,7,2),(3,7,2),(3,5,1),(6,8,2)]):
        t,F,chi,g,(x,y),ref,d=run(nm,s,r0,r1,K=K,rad=rad,order=o);out['btjd']=t+1000;out[f'K{K}r{rad}o{o}']=F
        B=b(t,F);ax[0].plot(B.index+1/12,B+i*yl*.12,'.-',label=f'K{K} r{rad} o{o}');ax[0].axhline(i*yl*.12,c='.8',lw=.5)
        if i==2: ax[1].plot(t,chi);ax[1].set_yscale('log');ax[2].plot(t,g[0],label='dx');ax[2].plot(t,g[1],label='dy');q=(t>a0)&(t<a1);ax[2].set_ylim(np.percentile(g[:,q],1),np.percentile(g[:,q],99));ax[2].legend()
    ax[0].set_xlim(a0,a1);ax[0].set_ylim(-.15*yl,1.5*yl);ax[0].grid();ax[0].legend();ax[0].set_title(nm)
    n=0
    for cx in range(3,18,2):
        for cy in range(3,18,2):
            if np.hypot(cx-x,cy-y)>4:
                B=b(t,run(nm,s,r0,r1,pos=(cx,cy))[1]);ax[3].plot(B.index+1/12,B,lw=.6);n+=1
    ax[3].set_ylim(-.15*yl,.6*yl);ax[3].set_title(f'{n} comps');ax[3].grid()
    plt.tight_layout();plt.savefig('tf.png',dpi=58);pd.DataFrame(out).to_csv(f'lc_{nm}_s{s}.csv',index=False)
