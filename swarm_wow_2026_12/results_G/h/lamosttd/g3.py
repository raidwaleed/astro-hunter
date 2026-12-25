from gx import *
def near(ra,dec,r=20):
    d=gaia(f"select source_id,ra,dec,phot_g_mean_mag as g,bp_rp,parallax,parallax_error as eplx,pmra,pmdec,radial_velocity as rv,radial_velocity_error as erv,rv_nb_transits as n,rv_renormalised_gof as gof,ruwe,teff,logg from gaiadr4.gaia_source where 1=contains(point('ICRS',ra,dec),circle('ICRS',{ra},{dec},{r/3600.}))")
    d['sep']=np.hypot((d.ra-ra)*np.cos(np.radians(dec)),d.dec-dec)*3600
    return d.sort_values('sep').drop(columns=['ra','dec']).round(3)
if __name__=='__main__':
    L=pd.read_csv('lrs_big.csv').set_index('gp')
    for i in map(int,sys.argv[1:]):
        r=L.loc[i];print(i,r.uid,r.ra,r.dec);print(near(r.ra,r.dec).to_string())
