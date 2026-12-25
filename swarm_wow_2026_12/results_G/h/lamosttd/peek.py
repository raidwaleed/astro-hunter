import requests,zlib,re,sys,time
for u in ["medcas/catdl?name=dr11_v2.0_MRS_mec.fits.gz","catdl?name=dr11_v2.0_LRS_mec.fits.gz","catdl?name=dr11_v2.0_LRS_wd.fits.gz"]:
    t=time.time()
    r=requests.get("https://www.lamost.org/dr11/v2.0/"+u,headers={"Range":"bytes=0-3000000"},timeout=100)
    b=zlib.decompressobj(31).decompress(r.content)
    print(u,len(r.content)/(time.time()-t)/1e6,"MB/s",len(b))
    i=b.find(b"XTENSION"); h=b[i:i+28800]
    cards=[h[k:k+80].decode('latin1') for k in range(0,len(h),80)]
    d={}
    for c in cards:
        if c.startswith("END "):break
        if c[8]=='=':d[c[:8].strip()]=c[10:].split('/')[0].strip()
    print(d.get('NAXIS1'),d.get('NAXIS2'))
    print([(d.get(f'TTYPE{k}'),d.get(f'TFORM{k}')) for k in range(1,int(d['TFIELDS'])+1)])
