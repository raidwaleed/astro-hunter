import requests,io,sys,pandas as pd,numpy as np
from astropy.io import ascii
S=pd.read_csv('src.csv')
for r in S.itertuples():
    try:
        t=requests.get('https://irsa.ipac.caltech.edu/cgi-bin/Gator/nph-query',params=dict(catalog='neowiser_p1bs_psd',spatial='cone',radius=3,radunits='arcsec',objstr=f'{r.ra} {r.dec}',outfmt=1,selcols='mjd,w1mpro,w1sigmpro,w2mpro,w2sigmpro,qual_frame,cc_flags'),timeout=70).text
        open(f'neo_{r.source_id}.tbl','w').write(t);d=ascii.read(t,format='ipac').to_pandas();d=d[d.qual_frame>0];d['v']=(d.mjd//90)
        print(r.source_id,len(d),[(int(g.mjd.mean()),round(1e3*(g.w1mpro.median()-d.w1mpro.median())),round(1e3*g.w1mpro.std()/len(g)**.5)) for k,g in d.groupby('v')],flush=True)
    except Exception as e: print(r.source_id,'FAIL',repr(e)[:100],flush=True)
