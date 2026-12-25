import requests,re,time
def run(q):
    s=requests.Session(); r=s.post("https://gea.esac.esa.int/tap-server/tap/async",data=dict(REQUEST="doQuery",LANG="ADQL",FORMAT="csv",QUERY=q,PHASE="RUN"),allow_redirects=False,timeout=30)
    u=r.headers.get('Location'); print(u,r.status_code)
    for i in range(12):
        p=s.get(u+'/phase',timeout=20).text
        if p in('COMPLETED','ERROR'): break
        time.sleep(3)
    print(p); print(re.sub(r'\s+',' ',s.get(u+('/error' if p=='ERROR' else '/results/result'),timeout=20).text)[-700:])
run("select g.source_id,g.phot_g_mean_mag from gaiadr4.gaia_source g where g.phot_g_mean_mag>=15 and g.phot_g_mean_mag<15.5 and g.dec>-28 and g.parallax>0.3 and g.parallax_over_error>4 and g.bp_rp<0.0 and g.phot_g_mean_flux_over_error*g.phot_g_mean_flux_over_error<2066.1*g.phot_g_n_obs")
