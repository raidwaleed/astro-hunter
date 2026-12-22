"""New survivors: verdict table, true period (P, 2P, 3P), GitHub lists with period match, Zenodo."""
import json,pandas as pd,glob,sys,subprocess
d=pd.DataFrame([json.loads(l) for l in open('vet.jsonl')]).drop_duplicates('tic',keep='last');old={json.loads(l)['tic'] for l in open('vet_prev.jsonl')}
o=pd.read_pickle('vet.jsonl.pkl');o['tce']=o.tic.astype(str).isin(set(open('tce_tics.txt').read().split()))
L={}
for f in glob.glob('gh3/*__*_tics.txt'):L[f.split('/')[-1].split('__')[0][:7]]=set(map(int,open(f).read().split()))
o['gh']=[','.join(sorted(k for k,v in L.items() if t in v)) for t in o.tic]
x=o.merge(d,on='tic',how='left');x=x[~x.tic.isin(old)].sort_values('snr_red',ascending=False);x.to_pickle('new.pkl')
print(len(x),x.px.value_counts(dropna=False).to_dict())
print(x[['tic','tmag','p','snr_red','rp','ntr','oe_sig','sec_sig','shape','px','px_off_sig','px_err','nb_sigma','nb_sep','nb_g','ruwe','tce','known','gh']].round(2).to_string())
open('q.txt','w').write('\n'.join(f'{a} {b}' for a,b in zip(x.tic,x.p)))
