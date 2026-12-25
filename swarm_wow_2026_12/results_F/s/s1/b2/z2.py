import requests,re,io,zipfile,gzip
ids='4803275133590057472 5495323759453731328 572050405006039680 268743186114277248 3141120625377122944 3163910134163924480 2627646732401762304 5630828263957402240 3021604948386994560 2177632840950804352'.split()
pat=re.compile('|'.join(ids).encode())
recs=[25384688,25106970]
for q in ('creators.name:Juenemann','"Gaia DR4" AND (brightenings OR "brightening events" OR flares OR transients) AND catalogue'):
    j=requests.get('https://zenodo.org/api/records',params=dict(q=q,size=15,sort='mostrecent'),timeout=30).json();print(q,j['hits']['total'],[(h['id'],h['metadata']['title'][:90]) for h in j['hits']['hits']])
for i in recs:
    j=requests.get(f'https://zenodo.org/api/records/{i}',timeout=30).json();print(i,j['metadata']['title'],[(f['key'],f['size']) for f in j['files']][:20])
    for f in j['files']:
        if f['size']>4e7: continue
        b=requests.get(f['links']['self'],timeout=40).content;B=[(f['key'],b)]
        if f['key'].endswith('.zip'): z=zipfile.ZipFile(io.BytesIO(b));B=[(k,z.read(k)) for k in z.namelist() if z.getinfo(k).file_size<2e8]
        for k,b in B:
            if k.endswith('.gz'): b=gzip.decompress(b)
            for m in set(pat.findall(b)): print('HIT',i,k,m,b[max(0,b.find(m)-60):b.find(m)+200])
