from per import *
import scipy.fft as sf, sys
DT=1/4096.; 
def fp(t,y,w,over=3):
    n=sf.next_fast_len(int(over*np.ptp(t)/DT)); g=np.bincount(np.round((t-t.min())/DT).astype(int),weights=w*y,minlength=n)
    F=sf.rfft(g.astype(np.float32)); P=2*np.abs(F)**2/w.sum(); f=np.arange(len(P))/(n*DT); k=(f>3)&(f<400); return f[k],P[k]
if __name__=='__main__':
  for n in sys.argv[2:]:
    L=ztf(n)
    for sel in ('zg','zr','zi','all'):
        q=[l for l in L if sel=='all' or l[1]==sel]
        if not q: continue
        t=np.concatenate([l[2] for l in q]); y=np.concatenate([l[3] for l in q]); w=np.concatenate([np.full(len(l[3]),1/np.var(l[3])) for l in q])
        f,P=fp(t,y,w,6); T=np.ptp(t); o=np.argsort(P)[::-1][:20000]; got=[]
        for i in o:
            if all(abs(f[i]-x)>3/T for x in got):
                got.append(f[i]); print(n,sel,len(t),'f=%.6f P=%.6f min dchi2=%.1f off %.4f'%(f[i],1440/f[i],P[i],f[i]-got[0]))
                if len(got)>5: break
        rng=np.random.default_rng(1); m=[fp(t,np.concatenate([rng.permutation(l[3]) for l in q]),w)[1].max() for k in range(int(sys.argv[1]))]
        print('  shuffles N',len(m),'max',np.round(sorted(m)[-4:],1),'median %.1f'%np.median(m),flush=True)
