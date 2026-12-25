# is P or 2P right? compare 2-harmonic (P) with 4-harmonic (2P) on MPC+Gaia; and folded amp
import sys,glob; from mpc import *
num=int(sys.argv[1]); f=float(sys.argv[2]); s=int(sys.argv[3])
S=pd.read_csv('sample.csv').set_index('number_mp'); sid=S.source_id[num]
o=pd.concat([pd.read_parquet(x,filters=[('source_id','==',sid)]) for x in glob.glob('obs_s*.parquet')]); p=clip(prep(o))
def chi(d,w,A,y,mult):
    t=d.t.values; B=[A]
    for m in mult: ph=m*(2*np.pi*f*t-2*s*d.lam.values); B+= [np.cos(ph)[:,None],np.sin(ph)[:,None]]
    X=np.hstack(B)*np.sqrt(w)[:,None]; c,*_=np.linalg.lstsq(X,y*np.sqrt(w),rcond=None); r=y*np.sqrt(w)-X@c; return r@r,c[A.shape[1]:]
w,A,y=ortho(p); d=load(num); d,w2,A2,y2,sg=fitclip(d)
for nm,D,W,AA,Y in (('Gaia',p,w,A,y),('MPC',d,w2,A2,y2)):
    n=len(D); c0=(W*Y*Y).sum()
    for lab,mu in (('sine',[1]),('+half freq (unequal maxima, P)',[1,.5]),('+1.5f',[1,.5,1.5]),('+2f',[1,2])):
        c,co=chi(D,W,AA,Y,mu); print(nm,n,lab,'log10 ratio',round(n/2*np.log10(c/c0),2),'amps(pp)',[round(2*np.hypot(co[2*i],co[2*i+1]),3) for i in range(len(mu))])
# independent halves of MPC
for q,k in (('stations A',d.stn.isin(['F51','F52'])),('stations B',~d.stn.isin(['F51','F52']))):
    e=d[k].reset_index(drop=True); e,w3,A3,y3,_=fitclip(e); ff,M=scan(e,w3,A3,y3,f-3,f+3); i=M.max(0).argmax(); print(q,len(e),'best f',ff[i],'log10p',len(e)/2*np.log10(1-M.max()), 'at f0',len(e)/2*np.log10(1-M.max(0)[abs(ff-f)<.001].max()))
