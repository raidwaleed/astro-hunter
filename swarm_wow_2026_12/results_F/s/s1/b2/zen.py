import requests,re,io,zipfile,gzip
ids=[l.split(',')[0] for l in open('/dev/null')] or ['4803275133590057472','5495323759453731328','572050405006039680','268743186114277248','3141120625377122944','3163910134163924480','2627646732401762304','5630828263957402240','3021604948386994560','2177632840950804352']
pat=re.compile('|'.join(ids).encode())
S={}
for q in ('"Gaia DR4" AND brightening','"Gaia DR4" AND dimming','"Gaia DR4" AND "epoch photometry"','"Gaia DR4" AND outburst','"Gaia DR4" AND "F stars"'):
    j=requests.get('https://zenodo.org/api/records',params=dict(q=q,size=25,sort='mostrecent'),timeout=30).json()
    for h in j['hits']['hits']: S[h['id']]=h
print(len(S),'records');n=0;tot=0
for i,h in S.items():
    if i in(25573205,25562509): print(i,h['metadata']['title'],re.sub('<[^>]+>',' ',h['metadata'].get('description',''))[:1500])
    for f in h.get('files',[]):
        if f['size']>8e6 or tot>1.5e8: continue
        try: b=requests.get(f['links']['self'],timeout=20).content
        except Exception: continue
        n+=1;tot+=len(b);B=[(f['key'],b)]
        if f['key'].endswith('.zip'):
            try: z=zipfile.ZipFile(io.BytesIO(b));B=[(k,z.read(k)) for k in z.namelist() if z.getinfo(k).file_size<3e7]
            except Exception: pass
        for k,b in B:
            if k.endswith('.gz'):
                try:b=gzip.decompress(b)
                except Exception:pass
            for m in set(pat.findall(b)): print('HIT',i,h['metadata']['title'][:90],k,m,b[max(0,b.find(m)-80):b.find(m)+200])
print('files scanned',n,tot/1e6,'MB')
