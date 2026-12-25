import sys; sys.path.insert(0,'/home/user/astro-hunter/swarm_wow_2026_12'); from tools import *
side=sys.argv[1]
c="source_id,median_mag_g_fov g,median_mag_bp bp,median_mag_rp rp,mad_mag_g_fov mad,iqr_mag_g_fov iqr,min_mag_g_fov mn,max_mag_g_fov mx,min_mag_bp,max_mag_bp,min_mag_rp,max_mag_rp,abbe_mag_g_fov abbe,skewness_mag_g_fov sk,kurtosis_mag_g_fov ku,num_selected_g_fov n,time_duration_g_fov dur,outlier_median_g_fov om,pearson_mag_bp_rp pbr,pearson_mag_g_rp pgr,in_vari_eclipsing_binary eb,in_vari_long_period_variable lpv,in_vari_yso yso,in_vari_rotation_modulation rot,in_vari_microlensing ml,in_vari_short_timescale sts,in_vari_cepheid cep,in_vari_rrlyrae rr"
if side=='dip': w="max_mag_g_fov-median_mag_g_fov>7*mad_mag_g_fov and max_mag_bp-median_mag_bp>0.03 and max_mag_rp-median_mag_rp>0.02 and median_mag_g_fov-min_mag_g_fov<0.4*(max_mag_g_fov-median_mag_g_fov)"
else: w="median_mag_g_fov-min_mag_g_fov>7*mad_mag_g_fov and median_mag_bp-min_mag_bp>0.03 and median_mag_rp-min_mag_rp>0.02 and max_mag_g_fov-median_mag_g_fov<0.4*(median_mag_g_fov-min_mag_g_fov)"
import re
pairs=re.findall(r"(\w+)(?: (\w+))?(?:,|$)",c)
ren={a:b for a,b in pairs if b}
c=",".join(a for a,b in pairs)
out=[]
for a,b in eval(sys.argv[2]):
    try:
        d=gaia(f"select {c} from gaiadr4.vari_summary where median_mag_g_fov between {a} and {b} and mad_mag_g_fov between 0.012 and 0.04 and num_selected_g_fov>=15 and abbe_mag_g_fov<0.4 and pearson_mag_bp_rp>0.6 and {w}",big=True,budget_s=900)
        print(side,a,b,len(d),flush=True); d=d.rename(columns=ren);out.append(d); pd.concat(out).to_csv(f'q_{side}_c.csv',index=False)
    except Exception as e: print(side,a,b,'FAIL',e,flush=True)
