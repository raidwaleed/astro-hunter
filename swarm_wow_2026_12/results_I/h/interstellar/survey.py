from lib import *
import glob,sys,pandas as pd
rng=np.random.default_rng(1); done=set()
rows=[]
for f in sorted(glob.glob('dl/*.json')):
    try: d=load(f)
    except Exception as x: print('bad',f,x); continue
    ng=[d['ng'][k] for k in K]; rt=rtab(d); y,t=go(d['el'],d['ep'],ng,rt); a0=invA(y)*1e6
    r=dict(name=d['name'],f=f,e=d['el'][0],q=d['el'][1],i=d['el'][5],helio=(1-d['el'][0])/d['el'][1]*1e6,orig=a0,ng=int(any(ng[:3])),other=str(d['ng'].get('other','')),arc=d['o'].get('data_arc'),n=d['o'].get('n_obs_used'),first=d['o'].get('first_obs'),last=d['o'].get('last_obs'),tp=d['el'][2])
    if d['C'] is not None:
        a=[]
        for el,n in clones(d,100,rng):
            if el[1]<=0: continue
            y,t=go(el,d['ep'],[n[k] for k in K],rt); a.append(invA(y)*1e6)
        a=np.array(a); r.update(med=np.median(a),sig=a.std(),fopen=(a<0).mean(),fout=(a<-1).mean(),lo=np.percentile(a,2.5),hi=np.percentile(a,97.5))
    rows.append(r)
d=pd.DataFrame(rows).sort_values('orig'); d.to_csv('survey.csv',index=False); print(len(d))
