import requests,time,json,os,fcntl,re,sys
F='dl/planets.json'
def get(jd):
    """barycentric ecliptic J2000 states AU, AU/day of Sun(10), 1..8 barycentres"""
    c=json.load(open(F)) if os.path.exists(F) else {}
    k=f'{jd:.4f}'
    if k in c: return c[k]
    lock=open('../../shared/horizons.lock','a'); fcntl.flock(lock,fcntl.LOCK_EX)
    out={}
    for b in ['10','1','2','3','4','5','6','7','8']:
        for t in range(6):
            try:
                r=requests.get('https://ssd.jpl.nasa.gov/api/horizons.api',params=dict(format='text',COMMAND=f"'{b}'",OBJ_DATA='NO',MAKE_EPHEM='YES',EPHEM_TYPE='VECTORS',CENTER="'@0'",REF_PLANE='ECLIPTIC',OUT_UNITS='AU-D',VEC_TABLE='2',CSV_FORMAT='YES',TLIST=k,TIME_TYPE='TDB'),timeout=30)
                l=r.text.split('$$SOE')[1].split('$$EOE')[0].strip().split(',')
                out[b]=[float(x) for x in l[2:8]]; break
            except Exception as ex: print('retry',b,ex,r.text[-300:] if 'r' in dir() else ''); time.sleep(3+3*t)
    fcntl.flock(lock,fcntl.LOCK_UN)
    if len(out)<9: raise SystemExit('horizons failed')
    c=json.load(open(F)) if os.path.exists(F) else {}
    c[k]=out; json.dump(c,open(F,'w')); return out
if __name__=='__main__': print(get(float(sys.argv[1])))
