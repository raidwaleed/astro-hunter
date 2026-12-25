import sys,glob; from mpc import *
num=int(sys.argv[1]); f0=float(sys.argv[2]); 
S=pd.read_csv('sample.csv').set_index('number_mp'); sid=S.source_id[num]
o=pd.concat([pd.read_parquet(x,filters=[('source_id','==',sid)]) for x in glob.glob('obs_s*.parquet')]); p=clip(prep(o)); w,A,y=ortho(p)
f,R,_=search(p); print('Gaia n',len(p),[(round(a,4),round(48/a,5),round(b,3),c) for a,b,c in peaks(f,R,8)])
k=abs(f-f0)<.01; print('Gaia at f0 lp',lp(R.max(0)[k].max(),len(p)))
d=load(num); d,w2,A2,y2,sg=fitclip(d); n=len(d); print(d.grp.value_counts().to_dict())
LO,HI=(float(x) for x in (sys.argv[3:5] if len(sys.argv)>4 else (f0-4,f0+4)))
ff,M=scan(d,w2,A2,y2,LO,HI,3); pk=peaks(ff,M,10); print('MPC',LO,HI,[(round(a,4),round(48/a,5),round(n/2*np.log10(1-b),1),c) for a,b,c in pk])
rng=np.random.default_rng(1); yy=rng.permutation(y2); yy=yy-A2@(A2.T@(w2*yy)); ff,M=scan(d,w2,A2,yy,LO,HI,3); print('null best',n/2*np.log10(1-M.max()))
