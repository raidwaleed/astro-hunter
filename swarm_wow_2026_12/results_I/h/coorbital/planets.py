import requests,re,json,time,sys,fcntl
EP=float(sys.argv[1])
ids={'sun':10,'mer':1,'ven':2,'emb':3,'ear':399,'moo':301,'mar':4,'jup':5,'sat':6,'ura':7,'nep':8}
o={}
lk=open('/tmp/claude-0/s/703135925861/scratchpad/wow/shared/horizons.lock','w'); fcntl.flock(lk,fcntl.LOCK_EX)
for k,v in ids.items():
    for tr in range(8):
        r=requests.get('https://ssd.jpl.nasa.gov/api/horizons.api',params=dict(format='json',COMMAND=f"'{v}'",OBJ_DATA='NO',MAKE_EPHEM='YES',EPHEM_TYPE='VECTORS',CENTER="'@0'",REF_PLANE='ECLIPTIC',TLIST=f"'{EP}'",TIME_TYPE='TDB',OUT_UNITS='AU-D',VEC_TABLE='2',CSV_FORMAT='YES'),timeout=40)
        try:
            b=r.json()['result'].split('$$SOE')[1].split('$$EOE')[0].strip().split(','); o[k]=[float(x) for x in b[2:8]]; break
        except Exception as e: print(k,r.status_code,r.text[:200]); time.sleep(3+3*tr)
    print(k,o.get(k))
json.dump(o,open(f'../planets_{EP}.json','w'))
