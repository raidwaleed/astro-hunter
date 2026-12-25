import zipfile,re,pandas as pd
z=zipfile.ZipFile('dl/cams/v3.xlsx'); f=z.open('xl/worksheets/sheet1.xml')
want=['C','D','AK','AP','AR','AQ','AS','AT','AU','BF','BH','BM','BO','BQ','BS','BZ','CC','CD']
pat=re.compile(rb'<c r="('+'|'.join(want).encode()+rb')\d+"[^>]*?>(?:<f>[^<]*</f>|<f[^>]*/>)?<v>([^<]*)</v>')
buf=b'';R=[]
while True:
    b=f.read(8<<20)
    buf+=b; k=buf.rfind(b'</row>')
    if k<0 and b: continue
    for r in buf[:k].split(b'</row>'):
        d=dict(pat.findall(r)); 
        if b'BF' in d: R.append([d.get(w.encode(),b'nan') for w in want])
    buf=buf[k:]
    if not b:break
d=pd.DataFrame(R,columns=want).apply(lambda s:pd.to_numeric(s.str.decode('ascii'),errors='coerce'))
d=d.rename(columns={'BF':'sol','CC':'scl','CD':'bet','AT':'vg','AK':'iau','BZ':'dbl'}); d=d.dropna(subset=['sol','scl','bet','vg'])
d['yr']=(pd.to_datetime('1899-12-30')+pd.to_timedelta(d.C,unit='D')).dt.year
print(len(d),d.dbl.value_counts().to_dict(),d.yr.value_counts().sort_index().to_dict()); d.to_parquet('cams.parquet')
