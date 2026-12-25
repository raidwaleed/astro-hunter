import sys; sys.path.insert(0,'/home/user/astro-hunter/swarm_wow_2026_12'); from tools import *
import threading
P={'L1':(60.95370,-49.91767),'L2':(60.27255,-48.16890)}
def run(n,svc,q):
    try:
        r=tap(svc,q,budget_s=100); s=r.to_string() if hasattr(r,'to_string') else str(r)
    except Exception as e: s='FAIL '+str(e)[:200]
    print('##',n,'\n',s[:2500],flush=True)
run('irsa euclid tables','irsa',"select table_name from tap_schema.tables where table_name like '%euclid%'")
run('euclid tables','euclid',"select table_name from tap_schema.tables where table_name like '%mer%' or table_name like '%dr1%'")
for k,(r,d) in P.items():
    run(k+' catwise','irsa',f"select ra,dec,w1mpro,w1sigmpro,w2mpro,w2sigmpro,pmra,pmdec from catwise_2020 where contains(point('ICRS',ra,dec),circle('ICRS',{r},{d},0.0017))=1")
    run(k+' gaia dr4','gaia',f"select source_id,ra,dec,phot_g_mean_mag,parallax,pmra,pmdec from gaiadr4.gaia_source where contains(point('ICRS',ra,dec),circle('ICRS',{r},{d},0.0014))=1")
    for t in ('ls_dr10.tractor','des_dr2.main','nsc_dr2.object','delve_dr3.objects'):
        c={'ls_dr10.tractor':'ra,dec,type,mag_g,mag_r,mag_i,mag_z','des_dr2.main':'ra,dec,wavg_mag_psf_g,wavg_mag_psf_r,mag_auto_g,mag_auto_r,mag_auto_i,mag_auto_z,extended_class_coadd','nsc_dr2.object':'ra,dec,gmag,rmag,imag,zmag,ndet,mjd,pmra,pmdec,class_star','delve_dr3.objects':'ra,dec'}[t]
        run(k+' '+t,'noirlab',f"select {c} from {t} where 't'=q3c_radial_query(ra,dec,{r},{d},0.0014)")
