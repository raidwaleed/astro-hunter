import sys; from wob import *
from astropy.time import Time; from astropy.coordinates import get_body_barycentric; import astropy.units as U
n=int(sys.argv[1]); Prot0=float(sys.argv[2])/24; Porb=float(sys.argv[3])
z=pd.read_csv(f'dl/fink_{n}.csv'); z.columns=[c.replace('i:','') for c in z.columns]; z=z[z.sigmapsf<0.12].sort_values('jd').drop_duplicates('jd'); b=SB.loc[n]
jd=z.jd.values; E=get_body_barycentric('earth',Time(jd,format='jd')).xyz.to(U.au).value.T; S=get_body_barycentric('sun',Time(jd,format='jd')).xyz.to(U.au).value.T; g=E-S
M=np.radians((b.ma+b.n*(jd-b.epoch))%360); e=M.copy()
for _ in range(30): e=e-(e-b.e*np.sin(e)-M)/(1-b.e*np.cos(e))
r=b.a*(1-b.e*np.cos(e)); a,d=np.radians(z.ra.values),np.radians(z.dec.values); u=np.c_[np.cos(d)*np.cos(a),np.cos(d)*np.sin(a),np.sin(d)]
ug=(u*g).sum(1); D=-ug+np.sqrt(ug**2-(g**2).sum(1)+r**2); R=np.linalg.norm(g,axis=1); al=np.degrees(np.arccos(np.clip((r**2+D**2-R**2)/(2*r*D),-1,1)))
t=jd-0.0057755*D-2455197.5; m=z.magpsf.values-5*np.log10(r*D); fid=z.fid.values
ap=np.r_[0,np.cumsum(np.diff(t)>120)]
cols=[]
for k in range(ap.max()+1):
    for f in (1,2):
        q=(ap==k)&(fid==f)
        if q.sum()>3: cols.append(q*1.0)
    q=ap==k; x=np.where(q,al,0); cols+= [x-q*al[q].mean(), np.where(q,np.exp(-al/2),0)]
B=np.array(cols).T
def fit(X,mm,w): 
    p=np.linalg.lstsq(X*w[:,None],mm*w,rcond=None)[0]; return mm-X@p
w=1/np.hypot(z.sigmapsf.values,0.03); res=fit(B,m,w)
ok=np.abs(res-np.median(res))<0.6; t,m,w,ap,B=t[ok],m[ok],w[ok],ap[ok],B[ok]; print(n,'points',ok.sum(),'apparitions',ap.max()+1,[int((ap==k).sum()) for k in range(ap.max()+1)],'rms before rotation',res[ok].std().round(3))
out=np.zeros(len(t)); 
for k in range(ap.max()+1):   # rotation per apparition (synodic)
    q=ap==k
    if q.sum()<40: out[q]=np.nan; continue
    Bk=B[q][:,np.abs(B[q]).sum(0)>0]; bst=None; T=np.ptp(t[q])
    for P in 1/np.arange(1/Prot0*(1-.004),1/Prot0*(1+.004),1/(8*T)):
        ph=2*np.pi*t[q]/P; X=np.c_[Bk]+0; X=np.c_[X,*[f(j*ph) for j in (1,2,3,4) for f in (np.cos,np.sin)]]
        rr=fit(X,m[q],w[q]); c=(np.minimum((rr*w[q])**2,9)).sum()
        if bst is None or c<bst[0]: bst=(c,P,rr)
    out[q]=bst[2]; r0=fit(Bk,m[q],w[q]); print(' app',k,'t %.0f-%.0f'%(t[q][0],t[q][-1]),'n',q.sum(),'Prot %.5f h'%(bst[1]*24),'rms %.3f -> %.3f'%(r0.std(),bst[2].std()),'phase angle',al[ok][q].min().round(1),al[ok][q].max().round(1))
np.savez(f'zt_{n}.npz',t=t,r=out,w=w,ap=ap)
# box search: dips (positive residual mag) per apparition at period P/1; two boxes half period apart allowed via P/2
def box(t,r,w,P,durs=(0.02,0.04,0.06)):
    ph=(t/P)%1; best_=(0,)
    for du in durs:
        for c in np.arange(0,1,du/2):
            i=np.abs((ph-c+.5)%1-.5)<du/2
            if i.sum()<6: continue
            W=w**2; d=(W[i]*r[i]).sum()/W[i].sum()-(W[~i]*r[~i]).sum()/W[~i].sum(); s=d/np.sqrt(1/W[i].sum()+1/W[~i].sum())
            if s>best_[0]: best_=(s,d,c,du,int(i.sum()))
    return best_
for k in range(ap.max()+1):
    q=(ap==k)&np.isfinite(out)&(np.abs(out)<0.45)
    if q.sum()<40: continue
    s0=[max((box(t[q],out[q],w[q],p) for p in np.linspace(P*(1-2e-3),P*(1+2e-3),5)),key=lambda x:x[0]) for P in (Porb,Porb/2)]
    rn=np.random.default_rng(k); al_=[max(box(t[q],out[q],w[q],p*x)[0] for x in np.linspace(1-2e-3,1+2e-3,5)) for p in rn.uniform(0.75,1.3,40)*Porb]
    print(' app',k,'n',q.sum(),'dip at P: S/N %.1f depth %.3f'%s0[0][:2],s0[0][2:],'| P/2: S/N %.1f depth %.3f'%s0[1][:2],s0[1][2:],'| other periods: median %.1f 95%% %.1f max %.1f'%(np.median(al_),np.percentile(al_,95),max(al_)))
