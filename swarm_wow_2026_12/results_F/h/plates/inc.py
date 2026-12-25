import sys;sys.path.insert(0,'.')
from score import *
out='all.csv';old=pd.read_csv(out) if os.path.exists(out) else pd.DataFrame(columns=['id'])
done=set(old.id);R=[]
for f in glob.glob('*.jsonl'):
    for l in open(f):
        try:r=json.loads(l)
        except Exception: continue
        if r['status']=='ok' and r['id'] not in done: R.append(r)
O=[o for o in map(one,R) if o]
for r in R:
    if r['kind']=='N':
        try: os.remove(f"lc/{r['id']}.csv.gz")
        except OSError: pass
d=pd.concat([old,pd.DataFrame(O)]);d.to_csv(out,index=False);print(len(R),len(d))
