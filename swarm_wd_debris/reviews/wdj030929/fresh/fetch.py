from pathlib import Path
import subprocess,csv,math,sys
from concurrent.futures import ThreadPoolExecutor
from astropy.table import Table
from astropy.io import fits
base='https://irsa.ipac.caltech.edu/ibe/data/wise/merge/merge_p1bm_frm/'
tail='?center=47.37202426,-69.07423262&size=192pix'
t=Table.read('raw/merge.tbl',format='ascii.ipac')
rows={}
for r in t:
    if int(r['band']) not in (1,2) or r['qual_frame']<5 or r['saa_sep']<=5 or r['moon_sep']<=25:continue
    scan=r['scan_id']
    fn='%03d'%r['frame_num']
    dist=math.hypot((r['crval1']-47.37202426)*0.357,r['crval2']+69.07423262)
    key=scan+fn
    band=int(r['band'])
    rows.setdefault(key,{})[band]=(dist,str(r['date_obs'])[:7],float(r['mjd_obs']))
def select():
    for ep,n in [('2010-05',22),('2024-05',16),('2010-11',22),('2023-11',16),('2023-05',16),('2014-05',14),('2014-11',14),('2022-11',14),('2018-05',10),('2018-11',10)]:
        opts=sorted((d[1][0],k) for k,d in rows.items() if len(d)==2 and d[1][1]==ep)
        for distance,k in opts[:n]:
            for band in (1,2):
                url=base+k[4:6]+'/'+k[:6]+'/'+k[6:]+'/'+k+'-w'+str(band)+'-int-1b.fits'+tail
                yield ('raw/'+k+'-'+str(band)+'.fits',ep,band,rows[k][band][2],url)
def get(v):
    name,ep,b,mjd,url=v
    p=Path(name)
    if not p.exists():
        result=subprocess.run(['curl','-fsSL','--max-time','42',url],capture_output=True)
        if result.returncode or len(result.stdout)<45000:return 0
        p.write_bytes(result.stdout)
    try:
        d,h=fits.getdata(p,header=True)
        assert h['BAND']==b and abs(h['MJD_OBS']-mjd)<0.001 and min(d.shape)>100
    except Exception as e:
        print(p,str(e)[:70],flush=True)
        return 0
    return 1
if __name__=='__main__':
    opts=list(select())
    with open('exposures.csv','w') as f:
        w=csv.writer(f);w.writerow(['path','season','band','mjd','url']);w.writerows(opts)
    n=0
    with ThreadPoolExecutor(6) as pool:
        for i,val in enumerate(pool.map(get,opts),1):
            n+=val
            if i%40==0 or i==len(opts):print(i,n,len(opts),flush=True)
