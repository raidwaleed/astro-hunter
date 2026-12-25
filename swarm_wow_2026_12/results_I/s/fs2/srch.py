# blind search of MPC magnitudes + test of Gaia peaks, P 0.48-2.34 h; one shuffled null per object
import sys,os; os.chdir('/tmp/claude-0/s/703135925861/scratchpad/wow/h/fastspin'); sys.path.insert(0,'.')
import mpc; from mpc import *
from astropy.timeseries import LombScargle
B='/tmp/claude-0/s/703135925861/scratchpad/wow/fs2/'
mpc.fetch=lambda n:pd.read_parquet(f'{B}obs/{n}.parquet').astype(object).where(lambda x:x.notna(),None)
FA,FB=20.5,100.
def blind(d,w,A,y,npk=6,refine=True):
    # both rotation senses with viewing-geometry phase; nuisance terms already projected out of y (full projection used in the refit below)
    f,M=scan(d,w,np.zeros((len(d),0)),y,FA,FB,ov=3); p=M.max(0); df=f[1]-f[0]; n=len(d); pk=[]; q=int(.01/df)
    for _ in range(npk):
        i=int(p.argmax()); pk.append(f[i]); p[max(0,i-q):i+q+1]=-1
    out=[]
    for fr in pk:
        ff,M=scan(d,w,A,y,fr-.004,fr+.004); m=M.max(0); i=m.argmax(); out.append((n/2*np.log10(1-m[i]),ff[i],2*np.sqrt(2*m[i]*(w*y*y).sum())))
    return sorted(out)
def obj(num,g,null=True):
    d=load(num); 
    if len(d)<60: return dict(num=num,nm=len(d),skip=1)
    d,w,A,y,sg=fitclip(d); n=len(d)
    if n<60: return dict(num=num,nm=n,skip=1)
    b=blind(d,w,A,y); r=dict(num=num,nm=n,T=np.ptp(d.t),sig=np.median(sg),b1=b[0][0],f1=b[0][1],a1=b[0][2],b2=b[1][0],f2=b[1][1],b3=b[2][0],f3=b[2][1])
    if null:
        rng=np.random.default_rng(num); yy=y.copy()
        for k in np.unique(d.grp): j=np.where(d.grp==k)[0]; yy[j]=y[rng.permutation(j)]
        z=blind(d,w,A,yy,4); r['nb']=z[0][0]
    if g is not None and len(g)>=25:
        p=clip(prep(g))
        if len(p)>=22:
            f,R,_=search(p,None,FA,FB); pk=peaks(f,R,15); m1=p.epoch.count(); r['ng']=len(p); r['g1']=lp(pk[0][1],len(p)); best=(0,0,0,0)
            for fr,rr,s in pk:
                ff,M=scan(d,w,A,y,fr-.003,fr+.003); m=M.max(0); i=m.argmax(); L=n/2*np.log10(1-m[i]); G=lp(rr,len(p)); best=min(best,(L+G,L,G,ff[i]))
            r.update(tot=best[0],tm=best[1],tg=best[2],tf=best[3])
            # Gaia power at the blind MPC peak
            k=abs(f-r['f1'])<.003; r['gb']=lp(R[:,k].max(),len(p)) if k.any() else 0
    return r
if __name__=='__main__':
    import glob,time
    L=[int(x) for x in open(B+sys.argv[1])]; part,N=int(sys.argv[2]),int(sys.argv[3]); L=L[part::N]
    S=pd.read_csv('sample.csv').set_index('number_mp').source_id; o=pd.concat([pd.read_parquet(x) for x in sorted(glob.glob('obs_s*.parquet'))]+([pd.read_parquet('obs_fast.parquet')] if 'ctl' in sys.argv[1] else []))
    if 'ctl' in sys.argv[1]: S=pd.concat([S,pd.read_csv('src_fast.csv').set_index('number_mp').source_id]); S=S[~S.index.duplicated()]
    ids=set(S.reindex(L).dropna()); o=o[o.source_id.isin(ids)]; G={i:g for i,g in o.groupby('source_id')}; del o
    C=['num','nm','T','sig','b1','f1','a1','b2','f2','b3','f3','nb','ng','g1','tot','tm','tg','tf','gb','skip']; fn=f'{B}out_{sys.argv[1]}_{part}.csv'; seen=set(pd.read_csv(fn).num) if os.path.exists(fn) else set(); fh=open(fn,'a')
    if not seen: fh.write(','.join(C)+'\n')
    todo=[n for n in L if n not in seen]; miss=0
    while todo:
        w8=[]
        for n in todo:
            if not os.path.exists(f'{B}obs/{n}.parquet'): w8.append(n); continue
            try: r=obj(n,G.get(S.get(n)),null=(n%4==0))
            except Exception as e: r=dict(num=n,skip=2); print(n,repr(e)[:150],flush=True)
            fh.write(','.join(str(r.get(c,'')) for c in C)+'\n'); fh.flush()
        dn=os.path.exists(B+'dl.done') and sys.argv[1] in open(B+'dl.done').read()
        if dn and len(w8)==len(todo): print('missing',len(w8)); break
        todo=w8; time.sleep(5)
    print('end',flush=True)
