import sys,os,json,time
P='/home/user/astro-hunter/swarm_tess_planets/wave6_hunt_2026_12'
sys.path.insert(0,P)
os.environ['NUMBA_CACHE_DIR']=os.path.join(os.path.dirname(os.path.abspath(__file__)),'nb')
sys.dont_write_bytecode=True
import numpy as np,pandas as pd
import lc;lc.THREADS=6
import measure as M, search as S
from concurrent.futures import ProcessPoolExecutor
COLS=('det','sml','lag','sys','sap')
def cl(o): return {k:(None if isinstance(v,(float,np.floating)) and not np.isfinite(v) else v.item() if isinstance(v,np.generic) else v) for k,v in o.items()}
def singles(c,rad,mass):
    """deepest isolated box event per star: max SNR over durations 2-14 h, red-noise scaled"""
    best=dict(ssnr=0)
    for s,(t,r,e) in enumerate(c):
        for D in (0.1,0.17,0.28,0.45):
            n=int(D*144); 
            tb=np.round(t*144).astype(int);k=tb-tb[0];N=k[-1]+1
            a=np.zeros(N);b=np.zeros(N);a[k]=r;b[k]=1
            A=np.convolve(a,np.ones(n),'same');B=np.convolve(b,np.ones(n),'same')
            ok=B>0.7*n;d=np.where(ok,A/np.maximum(B,1),np.nan)
            sc=1.4826*np.nanmedian(np.abs(d-np.nanmedian(d)))
            if not np.isfinite(sc) or sc<=0: continue
            i=int(np.nanargmin(d));x=-d[i]/sc
            if x>best['ssnr']:
                j=int(np.nanargmax(d))
                best=dict(ssnr=x,st=float((i+tb[0])/144),sdep=-d[i]*1e6,sdur=D,supsnr=d[j]/sc,sseg=s)
    return best
def tidy(c):
    """drop stretches under 1.5 d between gaps, and 1-2 point outliers (v1 finds were dominated by both)"""
    out=[]
    for t,r,e in c:
        b=np.r_[0,np.where(np.diff(t)>0.25)[0]+1,len(t)];k=np.zeros(len(t),bool)
        for i,j in zip(b,b[1:]):
            if t[j-1]-t[i]>1.5: k[i:j]=True
        t,r,e=t[k],r[k],e[k]
        if len(t)<200: continue
        p=np.r_[r[:3],r,r[-3:]];med=np.median(np.stack([p[i:i+len(r)] for i in range(7) if i!=3 ]),0)
        out_=(r<-4.5*e)&(med>-1.5*e)
        k=~out_;out.append((t[k],r[k],e[k]))
    return out
def events(c,p,t0,dur):
    ev=[]
    for t,r,e in c:
        step=max(10/1440,float(np.median(np.diff(t))));cy=np.round((t-t0)/p)
        for k in np.unique(cy):
            m=(cy==k)&(np.abs(t-t0-k*p)<dur/2)
            if m.sum()*step>=0.5*dur: ev.append((round(float(t0+k*p),2),round(-1e6*float(r[m].mean())),round(float(-r[m].mean()/e[m].mean()*m.sum()**.5),2)))
    return ev
def one(a):
    tic,sec,rad,mass,flip=a
    o=dict(tic=int(tic),rad=rad,mass=mass,flip=flip)
    try:
        meta,segs=lc.load_star(tic,sec,'lcs')
        if flip:
            for g in segs: g.update({k:2-g[k] for k in COLS if k in g})
        c=[x for x in (S.clean_segment(g,'det',0.9) for g in segs) if x];c=tidy(c)
        o['nsec']=len(c);o['sectors_got']=[g['sector'] for g in segs]
        if not c: return {**o,'status':'NO_DATA'}
        o['sig1h']=float(1e6*np.median(np.concatenate([x[2] for x in c]))/6**.5)
        r=S.search(c,rad,mass);o.update(r,status='OK');o.update(singles(c,rad,mass));o['ev']=events(c,r['p'],r['t0'],r['dur'])
        if r['snr']>=7:
            o.update(M.measure(segs,r['p'],r['t0'],r['dur']));
            if o.get('snr_red',0)>=6.5:o.update(M.apertures(segs,r['p'],r['t0'],r['dur']))
    except Exception as ex:o.update(status='ERROR',error=repr(ex)[:200])
    return cl(o)
def main(tab,out,flip,w,nmax,rev=False):
    d=pd.read_pickle(tab)
    done=set()
    if os.path.exists(out): done={json.loads(l)['tic'] for l in open(out)}
    J=[(r.tic,list(r.sec),float(r.rad),float(r.mass),flip) for r in d.itertuples() if r.tic not in done][:nmax]
    t0=time.time()
    with ProcessPoolExecutor(w) as ex,open(out,'a') as f:
        for i,o in enumerate(ex.map(one,J),1):
            f.write(json.dumps(o)+'\n');f.flush()
            if i%25==0:print(i,round(i/(time.time()-t0),2),'/s',flush=True)
    print('FINISHED',time.time()-t0,flush=True)
if __name__=='__main__':main(sys.argv[1],sys.argv[2],int(sys.argv[3]),int(sys.argv[4]),int(sys.argv[5]))
