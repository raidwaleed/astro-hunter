import pandas as pd,csv,re,numpy as np
d=pd.read_csv('survey.csv')
R=[r for r in csv.reader(open('code_orig.csv')) if len(r)==14 and re.match(r'[CA]/',r[0])]
c={}
for r in R:
    if re.match(r'-?[\d.]+$',r[-1]): c.setdefault(r[0],[]).append((r[1],float(r[-1])))
d['des']=[re.search(r'[CA]/\d+ [A-Z]+\d*(-[A-Z])?',str(n)).group(0) if re.search(r'[CA]/\d+ [A-Z]+\d*(-[A-Z])?',str(n)) else n for n in d.name]
d['code']=[' '.join(f'{m}:{v:.0f}' for m,v in c.get(x,[])) for x in d.des]
d['codemed']=[np.median([v for m,v in c[x]]) if x in c else np.nan for x in d.des]
d['snr']=-d['orig']/d.sig
d.to_csv('merged.csv',index=False)
