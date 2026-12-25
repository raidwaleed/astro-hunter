import sys; sys.path.insert(0,'/home/user/astro-hunter/swarm_wow_2026_12'); from tools import *
for n,r,d in [('5495',95.0220,-57.2458),('4803',89.8543,-43.5119),('3163',115.1389,13.0294)]:
    print(n,gaia(f"select source_id,ra,dec,phot_g_mean_mag,bp_rp,parallax,pmra,pmdec,ruwe,ipd_frac_multi_peak,phot_variable_flag from gaiadr4.gaia_source where 1=contains(point(ra,dec),circle({r},{d},0.0111))").to_string(),flush=True)
