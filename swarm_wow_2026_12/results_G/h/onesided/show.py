import json,glob,sys,pandas as pd,numpy as np
D=[json.loads(l) for f in glob.glob('ebs_*.jsonl') for l in open(f)]
print('stars',len(D),'with>=2 peaks',sum(any(len(r['pk'])>=2 for r in d['res']) for d in D),'err',sum('err' in d for d in D))
p=pd.read_csv('poolA.csv').set_index('tic')
R=[]
for d in D:
    r=d['res']
    if len(r)==0: continue
    ok=[x for x in r if x['p']<.02 and x['m']>=2]
    if not ok: continue
    # strongest amplitude among pairs
    R.append((len(ok),max(x['S'] for x in ok),d['tic'],r[0]['P'],d['h']['teff'],d['h']['tmag'],d['h']['crowd'],r[0]['lc'],[(len(x['pk']),x['m'],round(x['p'],3)) for x in r],[(round(a[0],2),a[1],round(a[2],2)) for a in ok[-1]['pr'][:4]],round(max(q[1] for q in ok[-1]['pk'])*1e3,2),str(p.name.get(d['tic'],''))+' '+str(p.typ.get(d['tic'],''))))
R.sort(reverse=True)
mn=int(sys.argv[1]) if len(sys.argv)>1 else 1
for x in R:
    if x[0]>=mn: print(x[0],round(x[1],1),x[2],'P%.4f'%x[3],x[4] and int(x[4]),x[5] and round(x[5],2),x[6] and round(x[6],2),'lc%.3f'%x[7],*x[8:])
print(len(R))
