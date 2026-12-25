import requests,re,io,tarfile,gzip
pat=re.compile('|'.join('4803275133590057472 5495323759453731328 572050405006039680 268743186114277248 3141120625377122944 3163910134163924480 2627646732401762304 5630828263957402240 3021604948386994560 2177632840950804352'.split()).encode())
for r in ['slopdealer/space-dealer-dr4-weirdzone-v6-million','slopdealer/space-dealer-dr4-weirdzone-v5-allsky','slopdealer/space-dealer-dr4-crossmodal-anomaly-and-emp-trap','Voyeger12/gaia-scanner','shunyaekam/astro-anomalies','m-kuehne/gaia-dr4-anomaly-search','YourKey/gaia-dr4-anomalies','Ryan-Clinton/SignalSearchYoke','meizcorn/gaia_DR']:
    try:
        q=requests.get(f'https://codeload.github.com/{r}/tar.gz/HEAD',timeout=25,stream=True);b=b''
        for c in q.iter_content(1<<20):
            b+=c
            if len(b)>6e7: break
        if q.status_code!=200: print(r,q.status_code,flush=True);continue
        n=0
        try:
          for m in tarfile.open(fileobj=io.BytesIO(b),mode='r|gz'):
            if not m.isfile() or m.size>1e8: continue
            d=tarfile.TarFile.extractfile
            x=None
            n+=1
        except Exception as e: pass
        t=tarfile.open(fileobj=io.BytesIO(b));k=0
        for m in t:
            if not m.isfile() or m.size>1.5e8: continue
            x=t.extractfile(m).read();k+=1
            if m.name.endswith('.gz'):
                try:x=gzip.decompress(x)
                except Exception:pass
            for h in set(pat.findall(x)): i=x.find(h);print('HIT',r,m.name,h,x[max(0,i-150):i+250])
        print(r,'files',k,'MB',len(b)/1e6,flush=True)
    except Exception as e: print(r,'FAIL',repr(e)[:100],flush=True)
