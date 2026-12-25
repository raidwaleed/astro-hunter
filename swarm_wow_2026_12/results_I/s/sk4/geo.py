import sys,subprocess,requests,fcntl,numpy as np,json,time
def geom(n):
    p=f'dl/hz{n}.txt'
    try: t=open(p).read()
    except FileNotFoundError:
        with open('/tmp/claude-0/s/703135925861/scratchpad/wow/locks/horizons.lock','w') as f:
            fcntl.flock(f,fcntl.LOCK_EX)
            q=dict(format='text',COMMAND=f"'{n};'",OBJ_DATA='NO',MAKE_EPHEM='YES',EPHEM_TYPE='OBSERVER',CENTER="'500@399'",START_TIME="'2005-01-01'",STOP_TIME="'2026-12-01'",STEP_SIZE="'2d'",QUANTITIES="'19,20,21,24,43'",CSV_FORMAT='YES',CAL_FORMAT='JD')
            t=requests.get('https://ssd.jpl.nasa.gov/api/horizons.api',params=q,timeout=100).text
        if '$$SOE' not in t: raise RuntimeError(t[:800])
        open(p,'w').write(t)
    h=[x for x in t.split('$$SOE')[0].split('\n') if 'Date' in x and ',' in x][0]
    rows=[r.split(',') for r in t.split('$$SOE')[1].split('$$EOE')[0].strip().split('\n')]
    return [c.strip() for c in h.split(',')],rows
if __name__=='__main__':
    for n in sys.argv[1:]:
        h,r=geom(int(n)); print(n,h,r[0])
        q=subprocess.run(['curl','-s','-m','90','-X','GET','-H','Content-Type: application/json','-d',json.dumps({"desigs":[n],"output_format":["OBS80"]}),'https://data.minorplanetcenter.net/api/get-obs'],capture_output=True).stdout
        open(f'dl/mpc{n}.json','wb').write(q); print(len(q))
