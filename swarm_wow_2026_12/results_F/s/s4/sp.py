import requests
P=dict(J2022=(305.71703,37.73899),J0353=(58.31558,9.94261),J1620=(245.03924,12.94648))
for n,(r,d) in P.items():
    for dr in ('dr19','dr18','dr17'):
        try:
            q=f"select s.specobjid,s.plate,s.mjd,s.fiberid,s.class,s.subclass,s.snmedian,s.run2d,s.z from SpecObjAll s where s.ra between {r-.002} and {r+.002} and s.dec between {d-.002} and {d+.002}"
            x=requests.get(f'https://skyserver.sdss.org/{dr}/SkyServerWS/SearchTools/SqlSearch',params=dict(cmd=q,format='csv'),timeout=25); print(n,dr,x.status_code,x.text[:500],flush=True)
            if x.ok: break
        except Exception as e: print(n,dr,repr(e)[:100],flush=True)
for n,(r,d) in P.items():
    try:
        x=requests.get('https://mast.stsci.edu/tesscut/api/v0.1/sector',params=dict(ra=r,dec=d,radius='0d'),timeout=40); print(n,[ (s['sector'],s['camera'],s['ccd']) for s in x.json()['results']],flush=True)
    except Exception as e: print(n,'tesscut',repr(e)[:100])
    try:
        import json
        rq={'service':'Mast.Caom.Filtered.Position','format':'json','params':{'columns':'obs_id,t_exptime,dataproduct_type,target_name,sequence_number','filters':[{'paramName':'obs_collection','values':['TESS']},{'paramName':'dataproduct_type','values':['timeseries']}],'position':f'{r}, {d}, 0.003'}}
        x=requests.post('https://mast.stsci.edu/api/v0/invoke',data={'request':json.dumps(rq)},timeout=40).json(); print(n,'TESS ts',[(a['obs_id'],a['t_exptime'],a['target_name']) for a in x.get('data',[])],flush=True)
    except Exception as e: print(n,'mast',repr(e)[:100])
