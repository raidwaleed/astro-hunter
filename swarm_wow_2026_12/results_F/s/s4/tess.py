import requests,json
for n,r,d in [('J2022',305.71703,37.73899),('J0353',58.31558,9.94261)]:
  for k in range(2):
    try:
        x=requests.get('https://mast.stsci.edu/vo-tap/api/v0.1/caom/sync',params=dict(LANG='ADQL',FORMAT='csv',QUERY=f"select obs_id,t_exptime,target_name from ivoa.obscore where obs_collection='TESS' and dataproduct_type='timeseries' and 1=contains(point('ICRS',s_ra,s_dec),circle('ICRS',{r},{d},0.003))"),timeout=45); print(n,x.status_code,x.text[:600],flush=True); break
    except Exception as e: print(n,repr(e)[:100],flush=True)
