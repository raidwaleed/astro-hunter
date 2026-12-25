import requests,json
for i in (93024263,67617330,116633596):
    j=requests.get(f'https://api.sdss.org/valis/target/pipelines/{i}',params=dict(pipe='boss',release='DR20'),timeout=40).json()
    print(i,json.dumps([{k:x.get(k) for k in ('location','coadd','mjd','fieldid','field','sn_median_all','fiberid')} for x in j['boss']])[:3000])
    if i==93024263: json.dump(j,open('valis.json','w'))
