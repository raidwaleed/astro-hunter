import requests,re,time
from concurrent.futures import ThreadPoolExecutor
def f(s):
    for k in range(5):
        try:
            r=requests.get(f"https://archive.stsci.edu/missions/tess/download_scripts/sector/tesscurl_sector_{s}_lc.sh",timeout=60)
            if r.status_code==200:
                return [(int(a.split('-')[2]),s,a) for a in re.findall(r'-o (\S+_lc.fits)',r.text)]
            if r.status_code==404: return []
        except Exception as e: pass
        time.sleep(3)
    print('FAIL',s,flush=True); return []
with ThreadPoolExecutor(5) as p, open('idx.csv','w') as o:
    o.write('tic,sector,file\n')
    for r in p.map(f,range(1,112)):
        for x in r: o.write('%d,%d,%s\n'%x)
        if r: print(r[0][1],len(r),flush=True)
