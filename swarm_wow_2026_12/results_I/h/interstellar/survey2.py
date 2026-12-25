from lib import *
import glob,sys,pandas as pd,warnings; warnings.filterwarnings('ignore')
sh=int(sys.argv[1]); rng=np.random.default_rng(100+sh); rows=[]; seen=set()
PN=['Sun','Ven','Ear','Mar','Jup','Sat','Ura','Nep']
import time
while True:
    fs=[f for f in sorted(glob.glob('dl/*.json')) if f not in seen and (int(f[3:-5])%2==sh)]
    fin='done' in open('fetch.log').read()
    for f in fs:
        seen.add(f)
        try: d=load(f)
        except Exception as x: print('bad',f,x,flush=True); continue
        ng=[d['ng'][k] for k in K]; rt=rtab(d); y,t,mb=go(d['el'],d['ep'],ng,rt,mind=True); a0=invA(y)*1e6
        yf,tf,mf=go(d['el'],d['ep'],ng,rt,dir=1,rmax=60.,mind=True)
        u=-y[3:]/np.linalg.norm(y[3:]); o=d['o']; j=np.argmin((np.minimum(mb,mf)/np.array([9,1,1,1,5.2,9.5,19,30]))[1:])+1
        r=dict(name=d['name'],f=f,e=d['el'][0],q=d['el'][1],i=d['el'][5],tp=d['el'][2],helio=(1-d['el'][0])/d['el'][1]*1e6,orig=a0,fut=invA(yf)*1e6,rf=np.linalg.norm(yf[:3]),dJ=min(mb[4],mf[4]),dS=min(mb[5],mf[5]),enc=f'{PN[j]}:{min(mb[j],mf[j]):.2f}',ng=int(any(ng[:3])),other=str(d['ng'].get('other','')),arc=o.get('data_arc'),n=o.get('n_obs_used'),first=o.get('first_obs'),last=o.get('last_obs'),rlon=np.degrees(np.arctan2(u[1],u[0]))%360,rlat=np.degrees(np.arcsin(u[2])))
        if d['C'] is not None:
            a=[]
            for el,n in clones(d,100,rng):
                if el[1]<=0 or el[0]<=0: continue
                y,t=go(el,d['ep'],[n[k] for k in K],rt); a.append(invA(y)*1e6)
            a=np.array(a); r.update(med=np.nanmedian(a),sig=np.nanstd(a),sigr=(np.nanpercentile(a,84)-np.nanpercentile(a,16))/2,fopen=np.nanmean(a<0),fout=np.nanmean(a<-10),nc=len(a))
        rows.append(r)
        if len(rows)%40==0: pd.DataFrame(rows).to_csv(f's{sh}.csv',index=False); print(len(rows),flush=True)
    if fin and not [f for f in glob.glob('dl/*.json') if f not in seen and int(f[3:-5])%2==sh]: break
    time.sleep(3)
pd.DataFrame(rows).to_csv(f's{sh}.csv',index=False); print('END',len(rows),flush=True)
