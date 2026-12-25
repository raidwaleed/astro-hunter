import requests,json,sys,re,os
os.environ['WOW_WORK']='/tmp/claude-0/s/552795760201/scratchpad/wow'
T=[int(x) for x in sys.argv[1:]]
rq={"service":"Mast.Catalogs.Filtered.Tic","format":"json","params":{"columns":"*","filters":[{"paramName":"ID","values":[str(x) for x in T]}]},"pagesize":50,"page":1}
for d in requests.post("https://mast.stsci.edu/api/v0/invoke",data={"request":json.dumps(rq)},timeout=60).json()['data']:
    print({k:d.get(k) for k in ('ID','HIP','TYC','GAIA','ra','dec','Vmag','Tmag','Teff','rad','mass','plx','ebv','contratio')})
