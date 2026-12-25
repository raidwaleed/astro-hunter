import requests,re,json
U={'User-Agent':'python-research-client'}
P={'P2447040':(196.57399,53.65201),'P2455498':(260.0219,53.9508),'P31715':(159.9288,-0.7079)}
S='https://skyserver.sdss.org/dr18/SkyServerWS/SearchTools/SqlSearch'
def q(s):
    r=requests.get(S,params={'cmd':s,'format':'json'},timeout=40,headers=U); 
    try: return r.json()[0]['Rows']
    except Exception: return r.text[:300]
for n,(a,d) in P.items():
    try:
        R=q(f"select s.specobjid,s.plate,s.mjd,s.fiberid,s.run2d,s.class,s.subclass,s.z,s.survey from specobjall s where s.ra between {a-.0012} and {a+.0012} and s.dec between {d-.0007} and {d+.0007}"); print(n,R,flush=True)
        for r in R if isinstance(R,list) else []:
            print(q(f"select h_alpha_flux,h_alpha_flux_err,h_alpha_eqw,h_beta_flux,h_beta_flux_err,oiii_5007_flux,oiii_5007_flux_err,nii_6584_flux,oi_6300_flux,sigma_balmer,sigma_forbidden from galspecline where specobjid={r['specobjid']}"),q(f"select bptclass,lgm_tot_p50,sfr_tot_p50 from galspecextra where specobjid={r['specobjid']}"),flush=True)
            u=f"https://data.sdss.org/sas/dr17/sdss/spectro/redux/{r['run2d']}/spectra/lite/{r['plate']:04d}/spec-{r['plate']:04d}-{r['mjd']}-{r['fiberid']:04d}.fits"
            if r['run2d'] in('26','103','104'): u=u.replace('/sdss/spectro','/sdss/spectro')
            b=requests.get(u,timeout=40,headers=U); print(u,b.status_code,len(b.content)); 
            if b.ok: open(f"spec_{n}_{r['mjd']}.fits",'wb').write(b.content)
    except Exception as e: print(n,'FAIL',str(e)[:200],flush=True)
