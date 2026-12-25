import requests,sys
for i in ['2058001302926573568','3302538209462061696','4463278341254993920','2058001307220831744']:
  for k in range(3):
    try:
        r=requests.get('https://gea.esac.esa.int/data-server/data',params=dict(ID=i,RETRIEVAL_TYPE='EPOCH_PHOTOMETRY',RELEASE='Gaia DR4',DATA_STRUCTURE='DATAMODEL_STANDARD',FORMAT='csv',VALID_DATA='false'),timeout=100)
        print(i,r.status_code,len(r.content),flush=True)
        if r.ok: open(f'gaia_{i}.zip','wb').write(r.content); break
    except Exception as e: print(i,repr(e)[:150],flush=True)
