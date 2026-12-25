# resonance check: for each object count clones librating in p:q, any resonant angle varpi/varpiN mix
import sys,glob,math,numpy as np
def run(fn):
    z=np.load(fn);o=z['out'];nep=z['nep'];t=z['t'];a=np.median(o[:,:,0],0)
    best=[]
    for q in range(1,13):
        for p in range(q+1,q*16):
            if math.gcd(p,q)>1: continue
            ar=np.median(nep[:,0])*(p/q)**(2/3)
            if abs(np.median(a)-ar)/ar>.012: continue
            if p-q>60: continue
            lam=o[:,:,3]+o[:,:,4]+o[:,:,5];vp=o[:,:,3]+o[:,:,4]
            ph=np.radians((p*lam-q*nep[:,1:2]-(p-q)*vp)%360)
            # running-window circular gap: librating fraction of windows with empty gap>40 deg
            W=8;n=len(t)//W;ok=np.zeros((W,ph.shape[1]))
            for w in range(W):
                for c in range(ph.shape[1]):
                    s=np.sort(ph[w*n:(w+1)*n,c]);g=np.max(np.diff(np.r_[s,s[0]+2*np.pi]));ok[w,c]=np.degrees(g)
            fr=(ok>40).mean(0);best.append((fr.mean(),(fr==1).mean(),p,q))
    best.sort(reverse=True);return a,o,best[:2]
if __name__=='__main__':
    for fn in sys.argv[1:] or sorted(glob.glob('int/*.npz')):
        try:
            a,o,b=run(fn);print(fn[4:-4],'a %.2f+-%.2f q %.1f'%(np.median(o[0,:,0]),o[0,:,0].std(),np.median(o[:,:,0]*(1-o[:,:,1]))),'da/a %.4f'%np.median(np.ptp(o[:,:,0],axis=0)/a),[f'{x[2]}:{x[3]} lib {x[0]:.2f} all {x[1]:.2f}' for x in b if x[0]>.1])
        except Exception as e: print(fn,e)
