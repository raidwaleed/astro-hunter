from ps2 import *; import time
o=pd.read_parquet('obs_fast.parquet'); s=pd.read_csv('src_fast.csv'); L=pd.read_csv('lcdb.csv').set_index('number_mp')
rng=np.random.default_rng(1); O=[]; t0=time.time()
for sid,num in zip(s.source_id,s.number_mp):
    p=prep(o[o.source_id==sid])
    if len(p)<20: continue
    p=clip(p); n=len(p); f,R,rms=search(p); pk=peaks(f,R,3)
    y=rng.permutation(p.g_mag_reduced.values); 
    w,a,yy=ortho(p); f2,R2,_=search(p,rng.permutation(yy)); q=peaks(f2,R2,1)[0]
    PL=L.P.get(num,np.nan); P=[48/x[0] for x in pk]
    O.append((num,n,rms,p.err.median(),PL,L.U.get(num),L.A.get(num),*P,pk[0][1],pk[1][1],lp(pk[0][1],n),lp(q[1],n),48/q[0]))
d=pd.DataFrame(O,columns='num n rms err PL U A P1 P2 P3 r1 r2 lp lpnull Pnull'.split()); d.to_csv('ctl2.csv',index=False)
d['ok']=(d.P1/d.PL-1).abs()<0.005; d['half']=(d.P1/d.PL*2-1).abs()<.005; d['dbl']=(d.P1/d.PL/2-1).abs()<.005
pd.set_option('display.width',220); print(d.sort_values('lp').head(45).round(4).to_string()); print(len(d),d.ok.sum(),(time.time()-t0)/len(d)); print(d.lpnull.describe())
