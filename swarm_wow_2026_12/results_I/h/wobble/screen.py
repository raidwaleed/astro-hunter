import sys; from conf import *
d=pd.read_parquet('all.parquet'); 
import io,re
L=set(pd.read_csv('astrometric_satellite_detections.csv').number_mp)|set(int(m[1]) for f in ('dl/lib24.tsv','dl/fpr343.csv','dl/fprtrend.csv') for l in open(f,errors='ignore') if (m:=re.match(r'\s*(\d+)(\.0)?\s*[\t,]',l)))
d=d[(d.num>1000)&(d.lp<-5.3)&(d.lp2-d.lp>1.3)&~d.num.isin(L)].sort_values('lp'); d=d[int(sys.argv[1])::2]
for n in d.num:
    o,_=load(n); w=windows(o['t']); W=w[-1]+1; N=len(w); f,c,c0=scan(o); b=best(f,c,c0,N); rng=np.random.default_rng(7); L_=[]
    for k in range(36):
        off=rng.uniform(-60,60,W)[w] if k%2 else np.zeros(N); f2,c2,c02=scan(o,t=o['t']+off,y=o['y']*rng.choice([-1,1],W)[w]); L_.append(best(f2,c2,c02,N)[1])
    L_=np.array(L_); print(n,'%.4f %.2f %.2f %.2f %.2f %.2f'%(b[0],b[1],b[4]-b[1],np.median(L_),L_.std(),(np.median(L_)-b[1])/L_.std()),flush=True)
