import requests,json,time,os,io,threading
import numpy as np,pandas as pd
U='https://api.starglass.cfa.harvard.edu/public/dasch/dr7/'
H={'Accept':'application/json','User-Agent':'python-requests'}
S=requests.Session()
def call(ep,pl,tries=6):
    err=None
    for k in range(tries):
        try:
            r=S.post(U+ep,json=pl,headers=H,timeout=60)
            if r.status_code==200: return r.json()
            err=f'{r.status_code} {r.text[:150]}'
            time.sleep(3*(k+1) if r.status_code==429 else 1.5)
        except Exception as e: err=repr(e)[:150]; time.sleep(2)
    raise RuntimeError(err)
def frame(d):
    return pd.read_csv(io.StringIO('\n'.join(d)),low_memory=False) if isinstance(d,list) and len(d) else pd.DataFrame()
def cat(ra,dec,r=10,ref='apass'):
    return frame(call('querycat',dict(refcat=ref,ra_deg=float(ra),dec_deg=float(dec),radius_arcsec=float(r))))
def lc(gb,rn,ref='apass'):
    p=f'lc/{ref}_{gb}_{rn}.csv.gz'
    if os.path.exists(p): return pd.read_csv(p,low_memory=False)
    d=frame(call('lightcurve',dict(refcat=ref,gsc_bin_index=int(gb),ref_number=int(rn))))
    d.to_csv(p,index=False); return d
