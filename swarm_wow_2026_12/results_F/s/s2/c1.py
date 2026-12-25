from d import *
from concurrent.futures import ThreadPoolExecutor
b=pd.read_csv('blue.csv')
b=b[(b.dec.between(-15,30))&(b.g.between(13.75,14.6))]
b=b.sort_values('bp_rp').reset_index(drop=True);print(len(b))
b['prio']=abs(b.bp_rp+0.36)*3+abs(b.dec-4)/60+abs(b.g-14.25)
b=b.sort_values('prio').head(130)
def f(r):
    try:
        out=[]
        for ref in('apass','atlas'):
            c=cat(r.ra,r.dec,5,ref)
            if len(c)==0: continue
            c=c.sort_values('num_matches',ascending=False).iloc[0];d=raw(c.gsc_bin_index,c.ref_number,ref)
            out.append(dict(source_id=int(r.source_id),ref=ref,file=f'raw_{ref}_{c.gsc_bin_index}_{c.ref_number}.csv.gz',std=c.stdmag,color=c.color))
        return out
    except Exception as e: return [dict(source_id=int(r.source_id),ref='ERR',file=repr(e)[:80])]
R=[]
with ThreadPoolExecutor(4) as ex:
    for o in ex.map(f,[r for r in b.itertuples()]):
        R+=o;pd.DataFrame(R).to_csv('comp_idx.csv',index=False)
print('done')
