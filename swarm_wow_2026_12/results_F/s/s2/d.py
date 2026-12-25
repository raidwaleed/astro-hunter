import requests,io,pandas as pd,numpy as np,time,os,json
U='https://api.starglass.cfa.harvard.edu/public/dasch/dr7/'
def call(ep,**pl):
    for k in range(5):
        try:
            r=requests.post(U+ep,json=pl,timeout=60,headers={'Accept':'application/json'})
            if r.status_code==200:return r.json()
            e=r.text[:150]
        except Exception as x:e=repr(x)[:150]
        time.sleep(2+3*k)
    raise RuntimeError(e)
def fr(x): return pd.read_csv(io.StringIO('\n'.join(x)),low_memory=False) if len(x)>0 else pd.DataFrame()
def cat(ra,dec,r=10,ref='apass'): return fr(call('querycat',refcat=ref,ra_deg=float(ra),dec_deg=float(dec),radius_arcsec=float(r)))
def raw(gb,rn,ref='apass'):
    p=f'raw_{ref}_{gb}_{rn}.csv.gz'
    if os.path.exists(p): return pd.read_csv(p,low_memory=False)
    d=fr(call('lightcurve',refcat=ref,gsc_bin_index=int(gb),ref_number=int(rn)));d.to_csv(p,index=False);return d
