import sys; from gan import *
T=pd.read_csv('targets.csv').set_index('source_id')
def fitp(t,y,w,f):
    a=2*np.pi*f*t; C=np.cos(a);S=np.sin(a); sw=w.sum()
    y=y-(w*y).sum()/sw; C=C-(w*C).sum()/sw; S=S-(w*S).sum()/sw
    cc=(w*C*C).sum();ss=(w*S*S).sum();cs=(w*C*S).sum();yc=(w*y*C).sum();ys=(w*y*S).sum();D=cc*ss-cs*cs
    a1=(yc*ss-ys*cs)/D;b1=(ys*cc-yc*cs)/D; return a1,b1,a1*yc+b1*ys
def load(i):
    r={b:v for b,v in prep(json.load(gzip.open(f'lc/{i}.json.gz')),T.ra[i],T.dec[i]).items() if len(v[0])>40}
    d=gl(i)
    for b in('g','bp','rp'):
        x=d[[b+'_obs_time',b+'_flux',b+'_flux_error']].dropna(); t=x.iloc[:,0].values+55197.; t=t-1.550519768e-8*(t-43144.0)
        f=x.iloc[:,1].values;m=np.median(f); r['G_'+b]=(t,f/m-1,x.iloc[:,2].values/m)
    o={}
    for b,(t,y,e) in r.items():
        s=1.4826*np.median(abs(y-np.median(y))); g=abs(y-np.median(y))<5*s; e=np.sqrt(e**2+0.005**2); t,y,e=t[g]-58900,y[g],e[g]
        c=max(1,np.std(y)/np.sqrt(np.mean(e**2)));  o[b]=(t,y,1/(e*c)**2)
    return o
def lsall(o,F,bs): return sum(np.array([fitp(*o[b],f)[2] for f in F])/2 for b in bs)
if __name__=='__main__':
  for i in map(int,sys.argv[1:]):
    o=load(i); print('\n##',i,{b:len(v[0]) for b,v in o.items()})
    f0=1440/pd.read_csv('old_hits.csv').set_index('sid').Phi[i]
    # Gaia only: blind search 22-490 c/d
    tg=o['G_g'][0]; df=0.2/(tg.max()-tg.min()); F=np.arange(22,490,df); P=np.zeros(len(F)); t,y,w=o['G_g']
    for a in range(0,len(F),20000):
        ff=F[a:a+20000]; A=2*np.pi*np.outer(ff,t); C=np.cos(A);S=np.sin(A);sw=w.sum(); yy=y-(w*y).sum()/sw
        C-=((C*w).sum(1)/sw)[:,None];S-=((S*w).sum(1)/sw)[:,None]; cc=(C*C*w).sum(1);ss=(S*S*w).sum(1);cs=(C*S*w).sum(1);yc=C@(w*yy);ys=S@(w*yy);D=cc*ss-cs**2
        P[a:a+20000]=(yc**2*ss+ys**2*cc-2*yc*ys*cs)/D/2
    X=P.copy();tops=[]
    for k in range(6): j=X.argmax();tops.append((round(F[j],4),round(1440/F[j],4),round(X[j],1)));X[abs(F-F[j])<0.02]=0
    print(' Gaia G blind top (f,P,pow):',tops)
    best=[]
    for k in range(-4,5):
        ff=np.arange(f0+k*1.0027379-0.014,f0+k*1.0027379+0.014,0.00005)
        z=lsall(o,ff,[b for b in('zg','zr') if b in o]); g=lsall(o,ff,['G_g','G_bp','G_rp']); s=z+g; j=s.argmax(); best.append((round(s[j],1),round(ff[j],5),round(1440/ff[j],6),round(z.max(),1),round(g.max(),1)))
    for b in sorted(best,reverse=True)[:5]: print('  joint,f,P,ZTFmax,Gaiamax',b)
    f=sorted(best,reverse=True)[0][1]; ff=np.arange(f-1e-4,f+1e-4,5e-7); s=lsall(o,ff,o.keys()); f=ff[s.argmax()]; ok=ff[s>s.max()-0.5]
    print(f'  P={1440/f:.7f} +- {1440/f**2*(ok.max()-ok.min())/2:.7f} min')
    for b,v in o.items():
        a1,b1,p=fitp(*v,f); se=np.sqrt(2/v[2].sum()); a2,b2,p2=fitp(*v,2*f); a3,b3,p3=fitp(*v,f/2)
        print(f'   {b}: amp {100*np.hypot(a1,b1):.2f}+-{100*se:.2f}% phase {np.arctan2(b1,a1)/2/np.pi%1:.3f}+-{se/np.hypot(a1,b1)/6.28:.3f} pow {p/2:.1f} | 2f amp {100*np.hypot(a2,b2):.2f} pow {p2/2:.1f} | f/2 pow {p3/2:.1f}')
