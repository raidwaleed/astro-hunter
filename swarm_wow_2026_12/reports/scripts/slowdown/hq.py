import io,sys,requests,warnings; warnings.filterwarnings('ignore')
from astropy.io.votable import parse_single_table
from concurrent.futures import ThreadPoolExecutor as T
B="ra between 302.4 and 303.4 and dec between -2.75 and -1.7"
Q={'xmm':f"select obsid,ra,dec,time,duration,name,status from xmmmaster where {B}",'swift':f"select obsid,ra,dec,start_time,xrt_exposure,name from swiftmastr where {B}",'chan':f"select obsid,ra,dec,time,exposure,name,detector from chanmaster where {B}",'nustar':f"select obsid,ra,dec,time,exposure_a,name from numaster where {B}",'rassbsc':f"select name,ra,dec,count_rate,exposure from rassbsc where {B}",'rassfsc':f"select name,ra,dec,count_rate,exposure from rassfsc where {B}",'suz':f"select obsid,ra,dec,exposure,object_name from suzamaster where {B}"}
def g(k):
    try:
        r=requests.get("https://heasarc.gsfc.nasa.gov/xamin/vo/tap/sync",params=dict(REQUEST='doQuery',LANG='ADQL',FORMAT='votable',QUERY=Q[k]),timeout=45); t=parse_single_table(io.BytesIO(r.content)).to_table().to_pandas()
        from astropy.coordinates import SkyCoord; c=SkyCoord(302.899379,-2.227928,unit='deg'); t['sep']=c.separation(SkyCoord(t.ra.astype(float),t.dec.astype(float),unit='deg')).arcmin if len(t) else []
        return k,t.sort_values('sep').head(14).to_string()
    except Exception as e: return k,repr(e)[:300]
with T(7) as p:
    for k,v in p.map(g,Q): print('==',k); print(v)
