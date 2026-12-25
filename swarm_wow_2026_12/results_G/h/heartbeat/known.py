import re,glob,csv
K={}
for f in glob.glob('lit/**/*',recursive=True):
    if not f.endswith(('.tex','.txt','.csv','.dat')): continue
    t=open(f,errors='ignore').read()
    a=f.split('/')[1]
    for m in re.finditer(r'(?<![\d.])(\d{6,10})(?![\d.])',t): K.setdefault(int(m.group(1)),set()).add(a)
    if 'full_catalog' in f:
        for r in csv.DictReader(open(f)): K.setdefault(int(float(r['tic_id'])),set()).add(a)
import json;json.dump({k:sorted(v) for k,v in K.items()},open('known_tics.json','w'));print(len(K))
from collections import Counter;print(Counter(x for v in K.values() for x in v))
