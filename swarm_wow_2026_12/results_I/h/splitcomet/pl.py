import subprocess,json,re,fcntl,time,numpy as np
lk=open('../../locks/horizons.lock','a');fcntl.flock(lk,fcntl.LOCK_EX)
out={}
for b in ['10','1','2','3','4','5','6','7','8']:
    for t in range(4):
        r=subprocess.run(['curl','-s','--max-time','30','-G','https://ssd.jpl.nasa.gov/api/horizons.api','-d','format=json']+sum([['--data-urlencode',x] for x in [f"COMMAND='{b}'","OBJ_DATA='NO'","MAKE_EPHEM='YES'","EPHEM_TYPE='VECTORS'","CENTER='@0'","REF_PLANE='ECLIPTIC'","TLIST='2461400.5'","OUT_UNITS='AU-D'","VEC_TABLE='2'","CSV_FORMAT='YES'"]],[]),capture_output=True,text=True).stdout
        r=json.loads(r)['result'] if r.startswith('{') else ''
        m=re.search(r'\$\$SOE\s*\n(.*)\n',r)
        if m: out[b]=[float(x) for x in m.group(1).split(',')[2:8]];break
        time.sleep(2)
    print(b,out.get(b))
json.dump(out,open('planets.json','w'))
