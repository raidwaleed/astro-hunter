import sys; sys.path.insert(0,'/home/user/astro-hunter/swarm_wow_2026_12'); from tools import *
import time
ids=[4803275133590057472,5495323759453731328,572050405006039680,268743186114277248,3141120625377122944,3163910134163924480,2627646732401762304,5630828263957402240,3021604948386994560,2177632840950804352]
L=','.join(map(str,ids))
t=gaia(f"select * from gaiadr4.gaia_source where source_id in ({L})",budget_s=100);t.to_csv('src.csv',index=False)
c=[x for x in ['source_id','ra','dec','l','b','parallax','parallax_error','pmra','pmdec','ruwe','phot_g_mean_mag','bp_rp','teff','teff_gspphot','logg','mh','ag','radial_velocity','rv_amplitude_robust','vbroad','phot_proc_flag','ipd_frac_multi_peak','non_single_star','phot_variable_flag'] if x in t.columns];print(t[c].to_string())
nb=[];F=[]
for r in t.itertuples():
    for k in range(2):
        try:
            q=gaia(f"select source_id,ra,dec,phot_g_mean_mag as g,bp_rp,distance(ra,dec,{r.ra},{r.dec})*3600 as d from gaiadr4.gaia_source where 1=contains(point(ra,dec),circle({r.ra},{r.dec},0.0125))",budget_s=60);q['t']=r.source_id;nb.append(q);break
        except Exception as e: print('nb',r.source_id,repr(e)[:80],flush=True)
    for k in range(2):
        try:
            q=gaia(f"select top 60 source_id,ra,dec,phot_g_mean_mag as g,bp_rp,distance(ra,dec,{r.ra},{r.dec}) as d from gaiadr4.gaia_source where 1=contains(point(ra,dec),circle({r.ra},{r.dec},1.0)) and phot_g_mean_mag between {r.phot_g_mean_mag-.8} and {r.phot_g_mean_mag+.8} and bp_rp between {r.bp_rp-.35} and {r.bp_rp+.35} order by d",budget_s=60);q['t']=r.source_id;F.append(q);print(r.source_id,len(q),q.d.max(),flush=True);break
        except Exception as e: print('F',r.source_id,repr(e)[:80],flush=True)
pd.concat(nb).to_csv('nb.csv',index=False);F=pd.concat(F);F.to_csv('field.csv',index=False)
open('ids.txt','w').write('\n'.join(map(str,sorted(set(F.source_id)|set(ids)))));print('DONE')
