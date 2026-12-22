"""New survivors: verdict table, true period (P, 2P, 3P), GitHub lists with period match, Zenodo."""
import json,pandas as pd,glob,sys,subprocess
d=pd.DataFrame([json.loads(l) for l in open('vet.jsonl')]).drop_duplicates('tic',keep='last');old={json.loads(l)['tic'] for l in open('vet_prev.jsonl')}
o=pd.read_pickle('vet.jsonl.pkl');o['tce']=o.tic.astype(str).isin(set(open('tce_tics.txt').read().split()))
L={}
for f in glob.glob('gh3/*__*_tics.txt'):L[f.split('/')[-1].split('__')[0][:7]]=set(map(int,open(f).read().split()))
o['gh']=[','.join(sorted(k for k,v in L.items() if t in v)) for t in o.tic]
E=[]
for n in('ttc','prsa'):
    for l in open(f'cat/{n}.tsv'):
        q=[a.strip() for a in l.split('\t')]
        if n=='ttc' and len(q)>16:
            try:E.append((float(q[1]),float(q[2]),float(q[4]),'TTC'))
            except ValueError:pass
        elif n=='prsa' and len(q)>10:
            try:E.append((float(q[2]),float(q[3]),float(q[9]),'TEB'))
            except ValueError:pass
import numpy as np
EA=np.array([e[:3] for e in E]);print('eclipsing binaries loaded',len(E))
def ebm(r):
    k=np.where(np.hypot((EA[:,0]-r.ra)*np.cos(np.radians(r.dec)),EA[:,1]-r.dec)*60<3)[0]
    return [(E[i][3],round(EA[i,2],4)) for i in k if any(abs(EA[i,2]*m/r.p-1)<.003 for m in(.25,1/3,.5,1,2,3,4))]
o['eb']=[ebm(r) for r in o.itertuples()]
x=o.merge(d,on='tic',how='left');x=x[~x.tic.isin(old)].sort_values('snr_red',ascending=False);x.to_pickle('new.pkl')
print(len(x),x.px.value_counts(dropna=False).to_dict())
print(x[['tic','tmag','p','snr_red','rp','ntr','oe_sig','sec_sig','shape','px','px_off_sig','px_err','nb_sigma','nb_sep','nb_g','ruwe','tce','known','gh','eb']].round(2).to_string())
open('q.txt','w').write('\n'.join(f'{a} {b}' for a,b in zip(x.tic,x.p)))
