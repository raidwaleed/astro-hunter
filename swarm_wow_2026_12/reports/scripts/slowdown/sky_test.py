# SkyMapper: one tone (and its half-period) on the reference clock, exposure smearing included
import io,contextlib,sys,numpy as np
src=open('/tmp/claude-0/s/692694774942/scratchpad/deep/more/test.py').read().split("n=pd.read_csv(D+")[0]
with contextlib.redirect_stdout(io.StringIO()): exec(src)
n=pd.read_csv('/tmp/claude-0/s/692694774942/scratchpad/deep/sky/phot.csv',dtype={'pid':str}); n=n[np.isfinite(n.mag)&(n.see<5)&(n.zs<.08)&(n.magerr<.3)].reset_index(drop=True)
lo,hi=(float(sys.argv[1]),float(sys.argv[2])) if len(sys.argv)>2 else (57100,57300); n=n[(n.t>lo)&(n.t<hi)].reset_index(drop=True); X=n.t.values-T0; ex=n.exp.values/86400
def orb(X,b): i='gri'.index(b)*7; v=co[i+1:i+7]; return sum(v[2*(h-1)]*np.cos(2*np.pi*h*X/Po)+v[2*(h-1)+1]*np.sin(2*np.pi*h*X/Po) for h in(1,2,3))
mp=dict(u='g',v='g',g='g',r='r',i='i',z='i'); B=[]
for b in 'uvgriz':
    m=(n.flt==b).values
    if m.sum()<4: 
        if m.any(): B.append(m*1.)
        continue
    o=orb(X,mp[b]); do=(orb(X+.002,mp[b])-orb(X-.002,mp[b]))/.004*Po/10; B+= [m*1.,m*o]
do=(orb(X+.002,'r')-orb(X-.002,'r'))/.004*Po/10; B.append(do); B=np.array(B); Y=n.mag.values; e=n.magerr.values
def tone(f_,fd_,h): ff=(f_+fd_*X)*h; p=2*np.pi*h*(f_*X+.5*fd_*X*X); at=np.sinc(ff*ex); return np.array([at*np.cos(p),at*np.sin(p)])
keep=np.ones(len(n),bool)
def fit(P,ss,k): M=(np.vstack([B,P])[:,k]/ss[k]).T; v,*_=np.linalg.lstsq(M,Y[k]/ss[k],rcond=None); r=Y[k]/ss[k]-M@v; return v,np.linalg.pinv(M.T@M),r@r,r
no=np.zeros((0,len(n))); ss=np.hypot(e,.2)
for _ in range(10):
    v,V,c,r=fit(no,ss,keep); a=Y-v@np.vstack([B]); md=1.4826*np.median(abs(a[keep]-np.median(a[keep]))); keep=abs(a-np.median(a))<4*md; v,V,c,r=fit(no,ss,keep); j=np.sqrt(max((r*r*ss[keep]**2).sum()/(keep.sum()-len(B))-np.mean(e[keep]**2),1e-4)); ss=np.hypot(e,j)
c0=c
if __name__=='__main__':
    print('SkyMapper images used',keep.sum(),'of',len(n),n[keep].flt.value_counts().to_dict(),'nights',len(set(np.floor(n.t[keep]))),'MJD %.0f to %.0f'%(n.t[keep].min(),n.t[keep].max()),'scatter without pulse %.3f'%j)
    for h,nm,pred in((1,'244 s tone',.105),(2,'122 s tone',None)):
        v,V,c,r=fit(tone(f,fd,h),ss,keep); A_=np.hypot(v[-1],v[-2]); ph=(np.arctan2(-v[-1],-v[-2])/2/np.pi)%1; ep=np.sqrt((V[-1,-1]+V[-2,-2])/2)/A_/2/np.pi; rf=(np.arctan2(-co[nC:][{1:1,2:11}[h]],-co[nC:][{1:0,2:10}[h]])/2/np.pi)%1
        rng=np.random.default_rng(3); g=[c0-fit(tone(f+rng.choice([-1,1])*rng.uniform(1,60),fd,h),ss,keep)[2] for _ in range(1500)]
        print('%s: half-range %.3f mag, improvement %.1f (unrelated periods reach that in %.4f of tries), brightest at phase %.3f +- %.3f; slowdown predicts %.3f'%(nm,A_,c0-c,np.mean(np.array(g)>=c0-c),ph,ep,rf))
    P=np.vstack([tone(f,fd,1),tone(f,fd,2)]); print('both tones improvement %.1f'%(c0-fit(P,ss,keep)[2]))
