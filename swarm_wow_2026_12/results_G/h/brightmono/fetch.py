import sys,os,io,time,requests,threading,numpy as np,pandas as pd,warnings
from astropy.io import fits
from concurrent.futures import ThreadPoolExecutor
warnings.filterwarnings('ignore')
L=threading.local()
def get(f):
    s=f.split('-s_lc')[0].split('-'); sec=s[1]; t=s[2]
    u=f"https://stpubdata.s3.us-east-1.amazonaws.com/tess/public/tid/{sec}/{t[:4]}/{t[4:8]}/{t[8:12]}/{t[12:]}/{f}"
    if not hasattr(L,'s'): L.s=requests.Session()
    for k in range(5):
        try:
            r=L.s.get(u,timeout=60)
            if r.status_code==200: return r.content
            if r.status_code==404: return None
        except requests.RequestException: pass
        time.sleep(2**k)
    raise RuntimeError('archive '+f)
def one(f):
    o='lc/'+f.replace('_lc.fits','.npz')
    if os.path.exists(o): return 'have'
    try: b=get(f)
    except Exception as e: return 'FAIL'
    if b is None: return '404'
    with fits.open(io.BytesIO(b),memmap=False) as h:
        d=h[1].data; hd=h[0].header; t=np.asarray(d['TIME'],float); q=np.asarray(d['QUALITY'])
        c={k:np.asarray(d[v],float) for k,v in dict(pdc='PDCSAP_FLUX',sap='SAP_FLUX',bkg='SAP_BKG',mx='MOM_CENTR1',my='MOM_CENTR2',px='POS_CORR1',py='POS_CORR2').items()}
        m=[hd['TICID'],hd['SECTOR'],hd['CAMERA'],hd['CCD'],hd['TESSMAG'] or 0,h[1].header.get('CROWDSAP') or 0]
    dump=t[((q&32)>0)&np.isfinite(t)]
    ok=np.isfinite(t)&((q&~(2048))==0)&np.isfinite(c['pdc'])&np.isfinite(c['sap'])
    if ok.sum()<1000: return 'empty'
    # keep the SAP outside PDC-good cadences too, for edges
    i=np.floor(t[ok]*144).astype(int); u,inv,n=np.unique(i,return_inverse=True,return_counts=True)
    out={'t':np.bincount(inv,t[ok])/n}
    for k,v in c.items():
        v=v[ok]; g=np.isfinite(v); out[k]=(np.bincount(inv[g],v[g],len(u))/np.maximum(np.bincount(inv[g],minlength=len(u)),1))
    kp=n>=3
    np.savez(o,meta=np.array(m,float),dump=dump,**{k:v[kp] for k,v in out.items()})
    return 'ok'
if __name__=='__main__':
    os.makedirs('lc',exist_ok=True)
    fs=open(sys.argv[1]).read().split(); n={}
    with ThreadPoolExecutor(6) as ex:
        for i,r in enumerate(ex.map(one,fs)):
            n[r]=n.get(r,0)+1
            if i%200==0: print(i,n,time.strftime('%T'),flush=True)
    print('done',n)
