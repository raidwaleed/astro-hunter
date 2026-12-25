import sys,os,numpy as np,requests
os.environ['WOW_WORK']='/tmp/claude-0/s/703135925861/scratchpad/wow'; sys.path.insert(0,'/home/user/astro-hunter/swarm_wow_2026_12')
sid,num,Pc=sys.argv[1],sys.argv[2],float(sys.argv[3])
import pandas as pd; F=sys.argv[5]
if 'T6051' in F:
    z=pd.read_pickle(F); print(z[['t','n','sd']].describe().loc[['min','max']].to_string()); g=z.rename(columns={'dec':'de'}).copy(); g['s']=g.sd; g=g.sort_values('t')
else:
    d=pd.read_pickle(F); d=d[d.al_orbit_residual.notna()]
    g=d.groupby('transit_id').agg(t=('epoch','mean'),y=('al_orbit_residual','mean'),s=('al_orbit_residual','std'),n=('epoch','size'),pa=('position_angle_scan','mean'),ra=('ra','mean'),de=('dec','mean')).sort_values('t'); g=g[g.n>=3]
t=g.t.values; jd=t+(2455197.5 if t.mean()<1e5 else 0)
q=requests.get('https://ssd.jpl.nasa.gov/api/horizons.api',params=dict(format='text',COMMAND=f"'{num};'",OBJ_DATA='NO',EPHEM_TYPE='VECTORS',CENTER="'@10'",REF_PLANE='FRAME',START_TIME=f"'JD{jd.min()-3}'",STOP_TIME=f"'JD{jd.max()+3}'",STEP_SIZE="'1d'",VEC_TABLE="'2'",OUT_UNITS="'AU-D'",CSV_FORMAT='YES'),timeout=60).text
def P(q): return np.array([[float(x) for i,x in enumerate(l.split(',')) if i in(0,2,3,4,5,6,7)] for l in q.split('$$SOE')[1].split('$$EOE')[0].strip().splitlines()])
V=P(q); E=P(requests.get('https://ssd.jpl.nasa.gov/api/horizons.api',params=dict(format='text',COMMAND="'399'",OBJ_DATA='NO',EPHEM_TYPE='VECTORS',CENTER="'@10'",REF_PLANE='FRAME',START_TIME=f"'JD{jd.min()-3}'",STOP_TIME=f"'JD{jd.max()+3}'",STEP_SIZE="'1d'",VEC_TABLE="'2'",OUT_UNITS="'AU-D'",CSV_FORMAT='YES'),timeout=60).text)
I=lambda A:np.column_stack([np.interp(jd,A[:,0],A[:,k]) for k in range(1,7)]); a,e=I(V),I(E); rho=a[:,:3]-e[:,:3]; D=np.linalg.norm(rho,axis=1)
ra,de,pa=np.radians([g.ra,g.de,g.pa]); print('sky check deg',np.degrees(np.median(np.arccos(np.clip((rho/D[:,None]*np.c_[np.cos(de)*np.cos(ra),np.cos(de)*np.sin(ra),np.sin(de)]).sum(1),-1,1)))).round(3))
ea=np.c_[-np.sin(ra),np.cos(ra),0*ra]; ed=np.c_[-np.sin(de)*np.cos(ra),-np.sin(de)*np.sin(ra),np.cos(de)]; u=ea*np.sin(pa)[:,None]+ed*np.cos(pa)[:,None]
km=1.495978707e8*np.radians(1/3.6e6); k=1/(D*km) # mas per km
r=a[:,:3]; v=a[:,3:]; T=v/np.linalg.norm(v,axis=1)[:,None]; R=r/np.linalg.norm(r,axis=1)[:,None]; H=np.cross(R,T); H/=np.linalg.norm(H,axis=1)[:,None]
th=np.arctan2((r*np.cross(H.mean(0),r[0])).sum(1),(r*r[0]).sum(1)); x=(jd-jd.mean())/1000; p=lambda W:(u*W).sum(1)*k
N=np.column_stack([p(T),p(T)*x,p(T)*np.cos(th),p(T)*np.sin(th),p(R),p(R)*np.cos(th),p(R)*np.sin(th),p(H)*np.cos(th),p(H)*np.sin(th)]) # small orbit correction
sg=np.sqrt((g.s.median()**2)/g.n.values+.3**2); y=g.y.values; tl=jd-D*.0057755183
def fit(X,y,w): Q,_=np.linalg.qr(X*w[:,None]); z=y*w; return z@z-((Q.T@z)**2).sum()
w=1/sg; N/=np.abs(N).max(0); win=np.cumsum(np.r_[0,np.diff(jd)>3]); print('transits',len(y),'windows',win.max()+1,'median D',np.median(D).round(2))
def scan(y,w,f):
    Q,_=np.linalg.qr(N*w[:,None]); z=y*w; z=z-Q@(Q.T@z); c0=z@z; out=np.empty(len(f)); B=u*k[:,None]
    t0=tl-tl.mean(); 
    for a0 in range(0,len(f),4000):
        ph=2*np.pi*np.outer(f[a0:a0+4000],t0); G=np.concatenate([np.cos(ph)[:,:,None]*B,np.sin(ph)[:,:,None]*B],2)*w[None,:,None]; G-=np.einsum('ij,kjl->kil',Q,np.einsum('ij,kil->kjl',Q,G))
        M=np.einsum('kil,kim->klm',G,G); b=np.einsum('kil,i->kl',G,z); out[a0:a0+4000]=c0-np.einsum('kl,kl->k',b,np.linalg.solve(M+1e-9*np.trace(M,axis1=1,axis2=2)[:,None,None]*np.eye(6),b[:,:,None])[:,:,0])
    return c0,out
f=np.arange(1/40,2.5,.12/np.ptp(tl)); c0,c=scan(y,w,f); print('chi2 no moon',c0.round(1),'(',len(y)-9,'dof )'); cc=c.copy()
for _ in range(4): j=cc.argmin(); print('  P %.4f d chi2 %.1f'%(1/f[j],cc[j])); cc[abs(f-f[j])<.004]=1e9
ff=np.linspace(1/Pc-.002,1/Pc+.002,3000); _,cl=scan(y,w,ff); b=ff[cl.argmin()]; print('near claim: P %.5f chi2 %.1f'%(1/b,cl.min()))
G=np.column_stack([N]+[np.cos(2*np.pi*b*(tl-tl.mean()))*u[:,i]*k for i in range(3)]+[np.sin(2*np.pi*b*(tl-tl.mean()))*u[:,i]*k for i in range(3)]); s=np.linalg.lstsq(G*w[:,None],y*w,rcond=None)[0]; A,B=s[-6:-3],s[-3:]; n=np.cross(A,B); n/=np.linalg.norm(n)
eps=.4090928; ec=[n[0],n[1]*np.cos(eps)+n[2]*np.sin(eps),-n[1]*np.sin(eps)+n[2]*np.cos(eps)]; S=np.linalg.svd(np.c_[A,B])[1]; print('semi-axes km',S.round(2),'pole ecl +-',np.degrees(np.arctan2(ec[1],ec[0])).round()%360,np.degrees(np.arcsin(ec[2])).round())
def axes(y,b):
    G=np.column_stack([N]+[np.cos(2*np.pi*b*(tl-tl.mean()))*u[:,i]*k for i in range(3)]+[np.sin(2*np.pi*b*(tl-tl.mean()))*u[:,i]*k for i in range(3)]); s=np.linalg.lstsq(G*w[:,None],y*w,rcond=None)[0]; return np.linalg.svd(np.c_[s[-6:-3],s[-3:]])[1]
rng=np.random.default_rng(int(sys.argv[6])); W=win.max()+1; m=[]
for _ in range(int(sys.argv[4])):
    sh=rng.permutation(W); yy=y.copy(); pool={i:y[win==i] for i in range(W)}; sg_=rng.choice([-1,1],W)
    for i in range(W): z=pool[sh[i]]*sg_[i]; yy[win==i]=np.resize(z,(win==i).sum())
    c0_,c_=scan(yy,w,f); S_=axes(yy,f[c_.argmin()]); m.append(c_.min()/c0_); print('S %.3f %.2f %.2f'%(m[-1],1/f[c_.argmin()],S_[1]/S_[0]))
print('real ratio %.3f ; scrambles n=%d min %.3f median %.3f'%(c.min()/c0,len(m),min(m),np.median(m)))
