import requests,zlib
for u,off,nm in [("medcas/catdl?name=dr11_v2.0_MRS_mec.fits.gz",15254,'m'),("catdl?name=dr11_v2.0_LRS_mec.fits.gz",4452,'l')]:
    r=requests.get("https://www.lamost.org/dr11/v2.0/"+u,headers={"Range":"bytes=0-400000"},timeout=100)
    b=zlib.decompressobj(31).decompress(r.content)
    i=b.find(b"XTENSION"); 
    e=b.find(b"END"+b" "*77,i); s=(e//2880+1)*2880
    n=0
    for k in range(0,(len(b)-s)//off):
        row=b[s+k*off:s+(k+1)*off]
        x=[z.strip().decode('latin1') for z in row.replace(b"\0",b" ").split(b"   ") if z.strip()]
        if len(' '.join(x))>400 and n<3: n+=1; print(k,x)
