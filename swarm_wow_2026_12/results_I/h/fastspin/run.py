import sys,glob,os,time,zlib; from ps2 import *
part=int(sys.argv[1]); np.random.seed(part); out=f'res{part}.csv'
S=pd.read_csv('sample.csv').set_index('source_id'); done=0
fh=open(out,'a'); 
if fh.tell()==0: fh.write('num,H,n,rms,err,f1,r1,s1,f2,r2,f3,r3,f4,r4,lp1,lp2,lpnull,fnull\n')
seen=set(pd.read_csv(out).num) if os.path.getsize(out) else set()
fs=[]
while True:
    fs=[f for f in sorted(glob.glob('obs_s*.parquet')) if f not in fs_done] if 'fs_done' in globals() else sorted(glob.glob('obs_s*.parquet'))
    if 'fs_done' not in globals(): fs_done=set()
    if not fs: 
        if os.path.exists('dls.done'): break
        time.sleep(5); continue
    for fn in fs:
        time.sleep(.5); o=pd.read_parquet(fn); fs_done.add(fn)
        for sid,g in o.groupby('source_id'):
            if (sid//10)%2!=part: continue
            h=S.loc[sid]; num=int(h.number_mp)
            if num in seen: continue
            p=prep(g)
            if len(p)<25: continue
            p=clip(p); n=len(p)
            if n<25: continue
            w,A,y=ortho(p); rms=np.sqrt((w*y*y).sum()); em=np.sqrt((w*p.err.values**2).sum())
            if rms<0.08 or rms<1.8*em: continue
            f,R,_=search(p); pk=peaks(f,R,4)
            ln=fn_=np.nan
            if num%4==0:
                f2,R2,_=search(p,np.random.permutation(y)); q=peaks(f2,R2,1)[0]; ln=lp(q[1],n); fn_=q[0]
            fh.write(','.join(map(str,[num,h.H,n,rms,em,pk[0][0],pk[0][1],pk[0][2],pk[1][0],pk[1][1],pk[2][0],pk[2][1],pk[3][0],pk[3][1],lp(pk[0][1],n),lp(pk[1][1],n),ln,fn_]))+'\n'); fh.flush()
