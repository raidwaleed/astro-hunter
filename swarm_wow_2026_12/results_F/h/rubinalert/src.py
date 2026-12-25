import requests,sys,pandas as pd,time
F="https://api.lsst.fink-portal.org/api/v1/sources"
C="r:diaObjectId,r:diaSourceId,r:ra,r:dec,r:band,r:midpointMjdTai,r:psfFlux,r:psfFluxErr,r:snr,r:templateFlux,r:templateFluxErr,r:templateMjdMax,r:reliability,r:isDipole,r:isNegative,r:extendedness,r:pixelFlags,r:trailLength,f:xm_simbad_otype,f:xm_gaiadr3_DR3Name,f:xm_gaiadr3_Plx,f:xm_tns_fullname,f:xm_tns_type,f:xm_tns_redshift,f:xm_vsx_Type,f:xm_legacydr8_zphot,f:xm_milliquas_type,f:xm_mangrove_lum_dist,f:clf_cats_class,f:clf_elephant_kstest_science,f:clf_elephant_kstest_template"
cls=sys.argv[1];d=pd.read_pickle(f'al_{cls}.pkl').drop_duplicates('oid');ids=d.oid.tolist()
out=[];B=40;t=time.time()
for i in range(0,len(ids),B):
  for k in range(2):
    try:
      r=requests.post(F,json={'diaObjectId':','.join(map(str,ids[i:i+B])),'columns':C},timeout=100);j=r.json();assert isinstance(j,list);out+=j;break
    except Exception as e: print('ERR',i,r.status_code if 'r' in dir() else '',str(e)[:80],flush=True)
  if (i//B)%10==0:
    print(i,len(ids),len(out),round(time.time()-t),flush=True)
s=pd.DataFrame(out);s.columns=[c[2:] for c in s];s.to_pickle(f'src_{cls}.pkl');print('DONE',cls,len(s),s.diaObjectId.nunique(),flush=True)
