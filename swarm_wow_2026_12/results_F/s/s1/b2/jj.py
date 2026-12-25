import requests,io,csv,zipfile
ids='4803275133590057472 5495323759453731328 572050405006039680 268743186114277248 3141120625377122944 3163910134163924480 2627646732401762304 5630828263957402240 3021604948386994560 2177632840950804352'.split()
for rec in(25384688,25581101):
  j=requests.get(f'https://zenodo.org/api/records/{rec}',timeout=30).json();print(rec,j['created'][:10],[(f['key'],f['size']) for f in j['files']])
  for f in j['files']:
    if f['size']<4e7 and f['key'].endswith('.csv'):
        t=requests.get(f['links']['self'],timeout=50).text.splitlines();h=t[0]
        for l in t[1:]:
            if any(i in l for i in ids): print(f['key'],l[:260])
    if 'README' in f['key']:
        import re;t=requests.get(f['links']['self'],timeout=30).text;print([t[m.start()-150:m.end()+250].replace('\n',' ') for m in re.finditer('(?i)brighten',t)][:5])
