import sys,time; from wob import *
def one(fn):
    out=fn.replace('dl/tr_','dl/res_').replace('.parquet','.csv')
    if os.path.exists(out): return
    D=pd.read_parquet(fn); rng=np.random.default_rng(int(fn[-14:-8])); R=[]
    for sid,q in D.groupby('source_id'):
        n=num(sid)
        if n not in SB.index or n<1000 or len(q)<55 or q.g.median()>18.7: continue
        try: o=prep(q,n)
        except Exception as e: continue
        N=len(o['t'])
        if N<28: continue
        f,c,c0=scan(o); b=best(f,c,c0,N); p,C,_=fitP(o,b[0]); w=windows(o['t']); nw=w[-1]+1
        off=rng.uniform(-60,60,nw)[w]; b2=(np.nan,np.nan)
        if n%3==0: f2,c2,c02=scan(o,t=o['t']+off); b2=best(f2,c2,c02,N)
        b3=(0,np.nan)
        if n%12==0: k=rng.permutation(N); f3,c3,c03=scan(o,y=(o["mas"][k]*o["k"]),sig=o["sm"][k]*o["k"]); b3=best(f3,c3,c03,N)
        R.append((n,N,nw,b[0],b[1],b[2],b[3],b[4],b2[1],b2[0],b3[1],np.linalg.norm(p[:3]),np.linalg.norm(p[3:6]),p[6],np.sqrt(c0/(N-1)),np.nanmedian(o['sm']),np.nanmedian(o['g']),np.median(o['k'])))
    pd.DataFrame(R,columns='num N nw P lp R P2 lp2 nw_lp nw_P ns_lp A B kph rchi smas g kmas'.split()).to_csv(out+'.tmp',index=False); os.rename(out+'.tmp',out)
idle=0
while idle<60:
    F=[x for x in sorted(glob.glob(H+'/dl/tr_*.parquet')) if not os.path.exists(x.replace('tr_','res_').replace('.parquet','.csv'))]
    if not F: idle+=1; time.sleep(5); continue
    idle=0
    for x in F[::-1]:
        try: t=time.time(); one(x); print(x[-10-4:],round(time.time()-t),flush=True)
        except Exception as e: print('ERR',x,repr(e)); time.sleep(3)
