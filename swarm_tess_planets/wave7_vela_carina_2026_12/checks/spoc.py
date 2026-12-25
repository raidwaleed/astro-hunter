import requests,json,sys,os,concurrent.futures as c
def q(svc,p):
    r=requests.post('https://mast.stsci.edu/api/v0/invoke',data={'request':json.dumps(dict(service=svc,params=p,format='json',pagesize=2000,page=1))},timeout=45);return r.json()['data']
o=q('Mast.Caom.Filtered',dict(columns='*',filters=[dict(paramName='target_name',values=['190500036']),dict(paramName='obs_collection',values=['TESS','HLSP'])]))
print(sorted({(x['provenance_name'],x['sequence_number'],x['t_exptime']) for x in o if x['dataproduct_type']=='timeseries'},key=str))
U={x['dataURL'] for x in o if x.get('dataURL') and x['dataURL'].endswith('_lc.fits') and x['provenance_name'] in('SPOC','TESS-SPOC')}
def g(u):
    f='w7/spoc/'+u.split('/')[-1]
    if not os.path.exists(f):
        r=requests.get('https://mast.stsci.edu/api/v0.1/Download/file',params={'uri':u},timeout=50);r.raise_for_status();open(f,'wb').write(r.content)
    return f,os.path.getsize(f)
with c.ThreadPoolExecutor(4) as e:
    for z in e.map(g,sorted(U)): print(z)
