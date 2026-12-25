# vet blind peaks: scan 1-100 c/d; is f1 the strongest anywhere? half frequency, time and station splits
import sys; from srch import *
c=pd.read_csv(sys.argv[1]); c=c[c.P<2.35]; k,N=int(sys.argv[2]),int(sys.argv[3])
fn=f'{B}vet.csv'; seen=set(pd.read_csv(fn).num) if os.path.exists(fn) else set()
def pw(d,f,h=.004):
    d=d.reset_index(drop=True)
    if len(d)<40: return np.nan
    d,w,A,y,sg=fitclip(d); ff,M=scan(d,w,A,y,f-h,f+h); return len(d)/2*np.log10(1-M.max())
for r in list(c.itertuples())[k::N]:
    if r.num in seen: continue
    try:
        raw=load(int(r.num)); d,w,A,y,sg=fitclip(raw); n=len(d); f=r.f1
        lo,Ml=scan(d,w,np.zeros((n,0)),y,1.,20.5,ov=3); L=n/2*np.log10(1-Ml.max(0)); j=L.argmin(); fr=lo[j]
        x,M=scan(d,w,A,y,fr-.004,fr+.004); low=n/2*np.log10(1-M.max()); flo=x[M.max(0).argmax()]
        dd=abs(lo-f); al=np.min([abs(dd-1.0027*q) for q in range(1,5)],0)<.06; Lx=L[~al].min(); flx=lo[~al][L[~al].argmin()]
        x,M=scan(d,w,A,y,f/2-.002,f/2+.002); hf=n/2*np.log10(1-M.max())
        tm=raw.t.median(); s1,s2=pw(raw[raw.t<tm],f),pw(raw[raw.t>=tm],f)
        g=raw.grp.astype(str).value_counts(); top=raw.grp.astype(str).isin(g.index[:2]); a,b=pw(raw[top],f),pw(raw[~top],f)
        row=[int(r.num),r.H,round(r.P,5),f,round(r.a1,3),round(r.b1,1),round(low,1),round(flo,4),round(Lx,1),round(flx,4),round(hf,1),*[round(v,1) for v in(s1,s2,a,b)],'/'.join(g.index[:2])]
    except Exception as e: print(r.num,repr(e)[:200]); continue
    new=not os.path.exists(fn); fh=open(fn,'a')
    if new: fh.write('num,H,P,f1,a1,b1,low,flow,low_noalias,flow_noalias,half,early,late,top2st,rest,st\n')
    fh.write(','.join(map(str,row))+'\n'); fh.close()
