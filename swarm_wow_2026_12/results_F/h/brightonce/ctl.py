import sys; sys.path.insert(0,'/home/user/astro-hunter/swarm_wow_2026_12'); from tools import *
C={'TYC2505-672-1':(148.29171,33.89797),'EECep':(332.34483,55.75672),'KIC8462852':(301.56438,44.45689),'Gaia17bpp':(294.3465,17.98414),'Kojima-1':(76.928,24.79900)}
o=[]
for n,(r,d) in C.items():
    x=gaia(f"select source_id,ra,dec,phot_g_mean_mag from gaiadr4.gaia_source where 1=contains(point(ra,dec),circle({r},{d},0.0014)) order by phot_g_mean_mag"); print(n,x.head(1).values,flush=True)
    if len(x): o.append((n,int(x.source_id[0])))
pd.DataFrame(o,columns=['n','id']).to_csv('ctl.csv',index=False)
ids=','.join(str(i) for _,i in o)
print(gaia(f"select source_id,median_mag_g_fov,mad_mag_g_fov,min_mag_g_fov,max_mag_g_fov,abbe_mag_g_fov,pearson_mag_bp_rp,in_vari_eclipsing_binary,in_vari_long_period_variable from gaiadr4.vari_summary where source_id in ({ids})").to_string())
