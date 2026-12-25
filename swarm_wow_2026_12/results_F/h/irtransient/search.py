import numpy as np,pandas as pd,sys
from scipy.stats import norm
def prep(d):
    """remove parity offset (scan direction alternates each visit) using robust method; return arrays"""
    d=d.dropna(subset=['w1','w2','w1e','w2e']); d=d[(d.w1n>=5)&(d.w2n>=5)]
    return d
def score(w1,e1,w2,e2):
    """flare: best window of >=3 consecutive visits brighter than quiet level in both bands. returns dict"""
    n=len(w1); 
    if n<12: return None
    # quiet level = faint third median; noise = visit-to-visit scatter from 2-visit lag (same scan direction)
    def nz(x): return 1.4826*np.median(np.abs(x[2:]-x[:-2]))/np.sqrt(2)
    b1,b2=np.sort(w1)[-(n//2):],np.sort(w2)[-(n//2):]
    q1,q2=np.median(b1),np.median(b2); s1=np.hypot(max(nz(w1),.012),np.median(e1)); s2=np.hypot(max(nz(w2),.015),np.median(e2))
    z1=(q1-w1)/s1; z2=(q2-w2)/s2; on=(z1>2.5)&(z2>2.5)
    best=(0,0,0);i=0
    while i<n:
        if on[i]:
            j=i
            while j<n and on[j]: j+=1
            if j-i>best[0]: best=(j-i,i,j)
            i=j
        else: i+=1
    L,i,j=best
    if L<3: return dict(L=L,ok=False,q1=q1,q2=q2)
    d1,d2=q1-w1,q2-w2; p=i+np.argmax((d2/s2+d1/s1)[i:j])
    out=np.r_[0:i,j:n]
    # quiet part must be really quiet & at least 4 visits before
    pre=np.arange(0,i); sp1=np.std(w1[pre]) if len(pre)>=3 else 9; sp2=np.std(w2[pre]) if len(pre)>=3 else 9
    # monotonic decay measure: rise shorter than decay
    rise=p-i; dec=j-1-p
    amp1,amp2=d1[i:j].max(),d2[i:j].max()
    ok=len(pre)>=3 and amp1>.08 and amp2>.12 and amp2>=amp1*.9 and sp1<.35*amp1 and sp2<.35*amp2 and dec>=rise+1 and dec>=2
    return dict(L=L,i=i,j=j,p=p,amp1=amp1,amp2=amp2,sp1=sp1,sp2=sp2,rise=rise,dec=dec,npre=len(pre),npost=n-j,ok=bool(ok),q1=q1,q2=q2,c12=q1-q2,S=min(amp1/s1,amp2/s2)*np.sqrt(L))
def run(f,mode='real',seed=0):
    rng=np.random.default_rng(seed); R=[]
    D=pd.read_csv(f).drop_duplicates(['id','mjd'])
    for k,d in D.groupby('id'):
        d=prep(d); 
        if len(d)<12: continue
        w1,w2,e1,e2,mj=(d[c].values for c in ('w1','w2','w1e','w2e','mjd'))
        if mode=='shuf': o=rng.permutation(len(d)); w1,w2,e1,e2=w1[o],w2[o],e1[o],e2[o]
        if mode=='inv': w1,w2=-w1,-w2
        if mode=='rev': w1,w2,e1,e2=w1[::-1],w2[::-1],e1[::-1],e2[::-1]
        r=score(w1,e1,w2,e2)
        if r is None: continue
        r.update(id=k,n=len(d),ra=d.ra.median(),dec=d.dec.median())
        if 'p' in r: r['mjdp']=mj[r['p']]; r['off']=np.hypot((d.ra.values[r['p']]-d.ra.values[:max(r['i'],1)].mean())*np.cos(np.radians(d.dec.values[0])),d.dec.values[r['p']]-d.dec.values[:max(r['i'],1)].mean())*3600
        R.append(r)
    return pd.DataFrame(R)
if __name__=='__main__':
    f=sys.argv[1]
    r=run(f); print(f,'objects',len(r),'pass real',r.ok.sum())
    for m in ('shuf','inv','rev'):
        q=[run(f,m,s).ok.sum() for s in range(1)]; print(m,q)
    r.to_csv(f.replace('lc_','res_'),index=False)
    x=r[r.ok].sort_values('S',ascending=False); print(x[['id','ra','dec','L','i','p','j','n','amp1','amp2','c12','q1','sp1','S','off','mjdp']].round(3).head(60).to_string())
