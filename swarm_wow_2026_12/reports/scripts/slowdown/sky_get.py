import csv,os,subprocess
from concurrent.futures import ThreadPoolExecutor as T
R=[r for r in csv.DictReader(open('/tmp/claude-0/s/692694774942/scratchpad/arch/skym.txt')) if 'fits' in r['format'] and float(r['exptime'])>=45]
R.sort(key=lambda r:(not 57100<float(r['mjd_obs'])<57300,float(r['mjd_obs'])))
def g(r):
    im=r['get_fits'].split('image=')[1].split('&')[0]; o='cut/%s.fits'%im
    if os.path.exists(o): return 'have'
    for k in range(4):
        p=subprocess.run(['curl','-s','-L','-m','60','-o',o+'.part','-w','%{http_code}','https://api.skymapper.nci.org.au/public/siap/dr4/get_image?image=%s&format=fits&pos=302.899379,-2.227928&size=0.11,0.11'%im],capture_output=True,text=True).stdout
        if p=='200' and os.path.getsize(o+'.part')>50000: os.rename(o+'.part',o); return 'ok'
    return 'fail '+p
with T(5) as p: L=list(p.map(g,R))
import collections; print(len(R),collections.Counter(L))
