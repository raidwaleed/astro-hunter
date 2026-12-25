import requests,os
from concurrent.futures import ThreadPoolExecutor
from io import BytesIO
os.makedirs('spocD',exist_ok=True)
x='0000000219422823';d='/'.join(x[i:i+4] for i in range(0,16,4))
def one(s):
    out=[]
    for kind,u in (('ts',f'https://archive.stsci.edu/hlsps/tess-spoc/s{s:04d}/target/{d}/hlsp_tess-spoc_tess_phot_{x}-s{s:04d}_tess_v1_lc.fits'),('q',f'https://archive.stsci.edu/hlsps/qlp/s{s:04d}/{d}/hlsp_qlp_tess_ffi_s{s:04d}-{x}_tess_v01_llc.fits')):
        try:
            r=requests.get(u,timeout=60); out.append((s,kind,r.status_code,len(r.content)))
            if r.status_code==200: open(f'spocD/{kind}_{s}.fits','wb').write(r.content)
        except Exception as e: out.append((s,kind,repr(e)[:80]))
    return out
with ThreadPoolExecutor(4) as ex:
    for r in ex.map(one,(4,5,6,31,32,33,64,67,87,94,98)): print(r,flush=True)
