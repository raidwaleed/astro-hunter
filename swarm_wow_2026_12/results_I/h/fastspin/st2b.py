# Gaia top peaks in 20.5-100 c/d (P 0.48-2.34 h) tested in narrow windows on MPC survey magnitudes
import sys,glob; from mpc import *
def two(num,g,npk=15,null=False,F=(20.5,100.)):
    p=clip(prep(g)); w,A,y=ortho(p); yy=np.random.permutation(y) if null else y
    f,R,_=search(p,yy,F[0],F[1]); pk=peaks(f,R,npk)
    d=load(num); d,w2,A2,y2,sg=fitclip(d); n=len(d); best=(0,)
    for fr,r,s in pk:
        ff,M=scan(d,w2,A2,y2,fr-.003,fr+.003); m=M.max(0); i=m.argmax(); s=1 if M[0,i]>M[1,i] else -1; L=n/2*np.log10(1-m[i])
        tot=L+lp(r,len(p))
        if tot<best[0]: best=(tot,L,lp(r,len(p)),fr,ff[i],s,2*np.sqrt(2*m[i]*(w2*y2*y2).sum()),2*np.sqrt(2*r*(w*y*y).sum()))
    return n,len(p),lp(pk[0][1],len(p)),best
if __name__=='__main__':
    mode=sys.argv[1]; np.random.seed(5)
    if mode=='ctl':
        s=pd.read_csv('src_fast.csv'); o=pd.read_parquet('obs_fast.parquet'); L=pd.read_csv('lcdb.csv').set_index('number_mp')
        lst=[(int(n),i) for n,i in zip(s.number_mp,s.source_id) if str(L.U.get(n)) in('3','3-') ]; fh=open('st2_ctl.csv','w')
        G={i:g for i,g in o.groupby('source_id')}
        # largest H range list of control
    else:
        r=pd.concat([pd.read_csv(f'res{i}.csv') for i in (0,1)]); r['gap']=r.lp2-r.lp1; r=r[~((r.gap>3)&(48/r.f1>2.34))]
        F=r[['f1','f2','f3','f4']].values; Q=r[['r1','r2','r3','r4']].values; lo=np.abs(F/4-np.round(F/4))*4; lm=np.min([abs(F-m*13.524) for m in range(1,8)],0); V=(F>20.5)&(F<60)&(lo>0.12)&(lm>0.3); LP=(r.n.values[:,None]-6)/2*np.log10(1-Q); r['dl']=np.where(V,LP,9).min(1)-r.lp1.values; r=r[r.dl<1.6]; PR=set(r.num); print('prio',len(PR)); r=r[(r.n>=28)&(r.rms>1.8*r.err)].assign(q=lambda x:x.rms/x.err).sort_values('dl'); S=pd.read_csv('sample.csv').set_index('number_mp').source_id
        o=pd.concat([pd.read_parquet(x) for x in sorted(glob.glob('obs_s*.parquet'))]); ids=S.loc[r.num]; o=o[o.source_id.isin(ids)]
        G={i:g for i,g in o.groupby('source_id')}; lst=[(int(n),S.loc[n]) for n in r.num if n>0]; print(len(lst),flush=True); fh=open('st2b.csv','w')
    fh.write('num,nm,ng,lpg1,tot,lpm,lpg,fg,fm,s,ampm,ampg,ntot\n')
    for k,(num,sid) in enumerate(lst):
        try:
            if len(G.get(sid,[]))<25: continue
            n,ng,l1,b=two(num,G[sid]); nt=np.nan
            if k%6==0 or mode=='ctl': nt=two(num,G[sid],null=True)[3][0]
            if len(b)<8: b=(0,)*8
            fh.write(','.join(map(str,[num,n,ng,l1,*b,nt]))+'\n'); fh.flush()
        except Exception as e: print(num,repr(e)[:150],flush=True)
