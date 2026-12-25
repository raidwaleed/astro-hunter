import requests,re,csv,io,zipfile
G=lambda n:requests.get(f'https://zenodo.org/api/records/25581101/files/{n}/content',timeout=50).content
t=G('stars.csv').decode();R=list(csv.DictReader(io.StringIO(t)));print(len(R),list(R[0])[:60])
r=[x for x in R if '4803275133590057472' in x.values()][0];print({k:v[:300] for k,v in r.items() if v})
B=[x for x in R if re.search('(?i)brighten|flare|burst',' '.join(v or '' for v in list(x.values())[3:6]))];print('described brightenings',len(B))
for x in B:
    v=list(x.values())
    try: bp=float(x.get('bp_rp') or v[10])
    except: bp=None
    if bp and .4<bp<.8: print(v[0],v[1],v[9:12],v[4][:230],'|',v[5][:110])
F=G('FINDS.md').decode();open('FINDS.md','w').write(F)
for k in('4803275133590057472','5495323759453731328','572050405006039680','268743186114277248','3141120625377122944','3163910134163924480','2627646732401762304','5630828263957402240','3021604948386994560'):
    for m in re.finditer(k,F): print('FINDS',k,F[max(0,m.start()-200):m.end()+900])
print([F[m.start()-200:m.end()+200].replace('\n',' ') for m in re.finditer(r'(?i)F[- ](type )?(stars|dwarfs)[^.]*bright|class of',F)][:5])
z=zipfile.ZipFile(io.BytesIO(G('all_reports.zip')));n=[k for k in z.namelist() if '4803275133590057472' in k or re.search(r'(^|/|_)0*1145\D',k)];print(n)
for k in n[:2]:
    if k.endswith(('.md','.txt','.html','.json')): print(z.read(k).decode(errors='replace')[:9000])
