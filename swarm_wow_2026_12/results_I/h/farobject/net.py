import requests,time,json,os,fcntl
def jpl(url,params,fn):
    if os.path.exists(fn): return open(fn).read()
    L=open('/tmp/claude-0/s/703135925861/scratchpad/wow/shared/jpl.lock','w')
    for k in range(12):
        fcntl.flock(L,fcntl.LOCK_EX)
        try:
            r=requests.get(url,params=params,timeout=30);t=r.text;ok=r.status_code==200 and len(t)>300
        except Exception as e: ok=False;t=str(e)
        fcntl.flock(L,fcntl.LOCK_UN)
        if ok: open(fn,'w').write(t);return t
        time.sleep(1.5+k)
    raise RuntimeError(t[:200])
def cov(des): return json.loads(jpl('https://ssd-api.jpl.nasa.gov/sbdb.api',{'sstr':des,'cov':'mat','full-prec':'true'},'cov/'+des.replace(' ','')+'.json'))
def planets(jd):
    o=[]
    for b in ['10','5','6','7','8']:
        t=jpl('https://ssd.jpl.nasa.gov/api/horizons.api',{'format':'text','COMMAND':f"'{b}'",'EPHEM_TYPE':'VECTORS','CENTER':"'@0'",'REF_PLANE':'ECLIPTIC','TLIST':str(jd),'TLIST_TYPE':'JD','TIME_TYPE':'TDB','OUT_UNITS':'AU-D','VEC_TABLE':'2','CSV_FORMAT':'YES','OBJ_DATA':'NO'},f'cov/p{b}_{jd}.txt')
        l=t.split('$$SOE')[1].split('$$EOE')[0].strip().split(',');o.append([float(x) for x in l[2:8]])
    return o
