from rv import *
import pandas as pd
D=[];n=[]
for m in (60621,60622):
    h=fits.open(f'dl/spec/full-93024263-{m}.fits')
    for x in h:
        if x.name.startswith('MJD_EXP'): 
            d=x.data; print(x.name,d.names[:8],10**d['loglam'].min(),10**d['loglam'].max()) if not n else 0
            w,f,iv=load(d); o=np.argsort(w); D.append((w[o],f[o],iv[o])); n.append((x.header['TAI-BEG']+450)/86400)
v,e,c=fit(D,(0,1,2,3)); print('per exposure',[(round(t,4),round(a),round(b)) for t,a,b in zip(n,v,e)],round(c,2)); t,v,e=np.array(n),v,e
# null: fit same-night pairs diff and random noise resampling of a constant star
rng=np.random.default_rng(0); h=[fits.open(f'dl/spec/full-93024263-{m}.fits')[1].data for m in (60621,60622)]; A=[load(d) for d in h]
v0,e0,_=fit(A); dv=[]
gW,gf,gi=A[1]
from scipy.ndimage import gaussian_filter1d
for k in range(40):
    s=np.where(gi>0,gf,np.nan); s=pd.Series(s).interpolate(limit_direction='both').values; s=gaussian_filter1d(s,6)
    B=[]
    for w,f,iv in A:
        m=np.interp(w,gW,s)*np.nanmedian(f)/np.nanmedian(gf); B.append((w,m+rng.normal(size=len(w))/np.sqrt(np.where(iv>0,iv,1e9)),iv))
    x,_,_=fit(B); dv.append(x[1]-x[0])
print('NULL constant-star noise sims: rms dv',np.std(dv).round(1),'max|dv|',np.max(np.abs(dv)).round(0),'observed',(v0[1]-v0[0]).round(0))
# all other stars on the same two field-nights
z=pd.read_pickle('boss_good.pkl'); a=z[(z.fieldid==109074)&(z.mjd==60621)].set_index('sdss_id').v; b=z[(z.fieldid==109074)&(z.mjd==60622)].set_index('sdss_id').v; d=(b-a).dropna()
print('same field, same two nights, other stars: n',len(d),'median dv',d.median().round(1),'MAD*1.48',(1.4826*(d-d.median()).abs().median()).round(1),'|dv|>150:',(d.abs()>150).sum())
c=np.load('dl/corv_h1.npz'); q=(c['mjd']>=60621)&(c['mjd']<=60622)&np.isfinite(c['v_rad']); x=pd.DataFrame({k:c[k][q] for k in ('sdss_id','mjd','v_rad','e_v_rad','dec','snr')}); p=x.drop_duplicates(['sdss_id','mjd']).pivot(index='sdss_id',columns='mjd',values='v_rad').dropna(); print('other WDs both nights',(p[60622]-p[60621]).round(0).to_dict())
