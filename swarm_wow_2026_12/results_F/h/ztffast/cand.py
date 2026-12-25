import sys,search;from search import *; import pandas as pd
from astropy.coordinates import SkyCoord
h=pd.read_csv('hits.csv').set_index('sid'); D=pd.read_csv('targets.csv').set_index('source_id')
for sid in map(int,sys.argv[1:]):
    r0=h.loc[sid]; js=json.load(gzip.open(f'lc/{sid}.json.gz')); r=prep(js,r0.ra,r0.dec); r={b:v for b,v in r.items() if len(v[0])>25}
    # refine
    f0=1440/r0.Phi; ff=np.linspace(f0-0.001,f0+0.001,4001); tot=0;al={}
    def amp(t,y,e,f):
        w=1/(e**2+0.0004); c=np.vander(t*0,1); A=np.array([np.ones_like(t),np.cos(2*np.pi*f*(t-58900)),np.sin(2*np.pi*f*(t-58900))]).T
        M=np.linalg.inv(A.T@(A*w[:,None])); x=M@(A.T@(w*y)); rr=y-A@x; s=np.sqrt(np.sum(w*rr*rr)/(len(t)-3)); return x,np.hypot(x[1],x[2]),np.sqrt(M[1,1])*s,np.sum(w*(y-np.sum(w*y)/w.sum())**2)-np.sum(w*rr*rr)
    q={}
    for b,(t,y,e) in r.items():
        s=1.4826*np.median(abs(y));g=abs(y)<5*s;q[b]=(t[g],y[g],e[g])
    def pw(f): return sum(amp(*q[b],f)[3]/np.var(q[b][1]*np.sqrt(1/(q[b][2]**2+.0004)))/2 for b in q if b!='zi')
    P=[pw(f) for f in ff[::8]]; f=ff[::8][int(np.argmax(P))]
    al=[(k,round(pw(f+k*1.0027379),1)) for k in (-2,-1,1,2)]; hf=round(pw(f/2),1); hf2=round(pw(f*2),1)
    print('\n',sid,SkyCoord(r0.ra,r0.dec,unit='deg').to_string('hmsdms',sep='',precision=1),f'G{r0.G:.2f} c{r0.bprp:.2f} M{r0.MG:.2f} P={1440/f:.6f} min pow={max(P):.1f} aliases{al} half-f{hf} 2f{hf2}')
    print(' plx',D.loc[sid,'Plx'],'Pwd',D.loc[sid,'Pwd'])
    for b,v in q.items():
        x,a,s,_=amp(*v,f); med=np.median(v[0]); hl=[]
        for lo,hi in((58000,59000),(59000,59700),(59700,61500)):
            g=(v[0]>lo)&(v[0]<hi)
            if g.sum()>25: xx,aa,ss,_=amp(*[z[g] for z in v],f); hl.append(f'{aa*100:.1f}+-{ss*100:.1f}% ph{(np.arctan2(xx[2],xx[1])/2/np.pi)%1:.2f}')
        print('  ',b,len(v[0]),f'amp {a*100:.2f}+-{s*100:.2f}%',f'ph{(np.arctan2(x[2],x[1])/2/np.pi)%1:.3f}',hl)
