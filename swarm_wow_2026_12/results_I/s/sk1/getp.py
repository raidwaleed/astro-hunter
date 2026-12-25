import json,re,time,urllib.request,urllib.parse,sys
out={}
for ep in map(float,sys.argv[1:]):
  out[ep]={}
  for b in ['10','1','2','3','4','5','6','7','8']:
    q=dict(format='json',COMMAND="'%s'"%b,OBJ_DATA='NO',MAKE_EPHEM='YES',EPHEM_TYPE='VECTORS',CENTER="'500@0'",TLIST="'%.4f'"%ep,REF_PLANE='ECLIPTIC',REF_SYSTEM='ICRF',OUT_UNITS='AU-D',VEC_TABLE='2',CSV_FORMAT='YES')
    for t in range(6):
      try:
        r=json.loads(urllib.request.urlopen('https://ssd.jpl.nasa.gov/api/horizons.api?'+urllib.parse.urlencode(q),timeout=40).read())['result']
        l=r.split('$$SOE')[1].split('$$EOE')[0].strip().split(',');out[ep][b]=[float(x) for x in l[2:8]];break
      except Exception as e: print(b,t,e);time.sleep(3)
json.dump(out,open('planets.json','w'));print({k:len(v) for k,v in out.items()})
