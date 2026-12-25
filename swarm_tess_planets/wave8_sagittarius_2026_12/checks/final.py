import json,pandas as pd,collections,re
v=pd.DataFrame([json.loads(l) for l in open('w8/vet.jsonl')]).drop_duplicates('tic',keep='last');p=pd.read_pickle('w8/pass_lists.pkl');print(len(v),'of',len(p),collections.Counter(v.px))
m=v.merge(p,on='tic').sort_values('snr_red',ascending=False);m['odd']=(m.odd_ppm/1e3).round(1);m['even']=(m.even_ppm/1e3).round(1);m.to_pickle('w8/final.pkl')
x=m[m.px!='NEB'];print(x[['tic','px','tmag','rad','p','snr_red','rp','ntr','odd','even','sec_sig','half_sig','shape','px_east','px_north','px_err','px_off_sig','lists']].round(1).to_string());print(x[['tic','px_detail']].to_string())
print('bright neighbours');
for r in m[m.px!='ON-TARGET'].itertuples():
    q=re.search(r'but ([\d.]+)" from Gaia (\d+) \(dG=([+-][\d.]+), ([\d.]+)"',str(r.px_detail))
    if q and float(q[1])<6 and float(q[3])<1: print(r.tic,round(r.p,4),'depth %.0f'%r.depth_ppm,'dG',q[3],'sep',q[4],q[2],r.lists)
