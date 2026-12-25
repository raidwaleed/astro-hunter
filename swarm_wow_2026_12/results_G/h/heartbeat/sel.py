from scan import *
d=pd.read_csv('ranked.csv')
s=d[(d.R1<50)&(d.rp>1.6*d.R1)&(d.amp>400)&(d.significance>14)&(d.k1>8)&(d.dphi<.04)&(d.g<12.8)].copy()
print(len(s),(s.period>12).sum())
ids=s.source_id.tolist();out={}
from concurrent.futures import ThreadPoolExecutor
ch=[ids[i:i+400] for i in range(0,len(ids),400)]
with ThreadPoolExecutor(4) as ex:
    for o in ex.map(tics,ch): out.update(o)
s['tic']=[int(out[i]['ID']) if i in out else -1 for i in s.source_id]
s['Tmag']=[out[i]['Tmag'] if i in out else np.nan for i in s.source_id]
s['Rtic']=[out[i]['rad'] if i in out else np.nan for i in s.source_id]
K=json.load(open('known_tics.json'));s['known']=[';'.join(K.get(str(t),[])) for t in s.tic]
# VSX HB cone
v=[l.split('\t') for l in open('lit/vsx_hb.tsv') if not l.startswith('#') and l.count('\t')==5][3:]
v=[(float(x[1]),float(x[2]),x[0].strip(),float(x[5] or 0)) for x in v]
import astropy.units as u;from astropy.coordinates import SkyCoord
c=SkyCoord([x[0] for x in v]*u.deg,[x[1] for x in v]*u.deg);i,sep,_=SkyCoord(s.ra.values*u.deg,s.dec.values*u.deg).match_to_catalog_sky(c)
s['vsxhb']=[v[k][2] if q<8 else '' for k,q in zip(i,sep.arcsec)]
s.to_csv('sel.csv',index=False)
print((s.tic>0).sum(),(s.known!='').sum(),(s.vsxhb!='').sum())
k=s[(s.known!='')|(s.vsxhb!='')];print(k[['tic','period','eccentricity','amp','dphi','known','vsxhb']].to_string())
