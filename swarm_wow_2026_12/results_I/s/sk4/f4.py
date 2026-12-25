import sys; sys.path.insert(0,'/home/user/astro-hunter/swarm_wow_2026_12')
from tools import *
import re,html
sb=pd.read_parquet('/tmp/claude-0/s/703135925861/scratchpad/wow/shared/sbdb.parquet',columns=['pdes','H','diameter','a','class'])
sb['n']=pd.to_numeric(sb.pdes,errors='coerce'); sb=sb.dropna(subset=['n']); sb['n']=sb.n.astype(int)
sat=gaia("select distinct number_mp from gaiadr4.astrometric_satellite_detections"); print('sat',len(sat))
j=open('dl/jm.html',errors='ignore').read(); jn=set(int(x) for x in re.findall(r'\((\d+)\)|>\s*(\d+) [A-Z]',j) for x in x if x)
s=gaia("select source_id,number_mp,n_observations,h_state_vector,epoch_state_vector from gaiadr4.sso_source where number_mp<30000 and number_mp>0 and n_observations between 560 and 800",big=True)
s=s.merge(sb,left_on='number_mp',right_on='n')
q=s[s.H.between(12.2,12.95)&s.diameter.between(7,12)&s.a.between(2.95,3.3)&~s.number_mp.isin(sat.number_mp)&~s.number_mp.isin(jn)]
print(len(s),len(q)); q=q.sample(40,random_state=5)
k=gaia("select source_id,number_mp,n_observations,h_state_vector,epoch_state_vector from gaiadr4.sso_source where number_mp in (6051,14254,4337,3220,4492,317,939)")
a=pd.concat([q,k]); a.to_parquet('sel.parquet')
d=gaia("select source_id,transit_id,fov,epoch,epoch_utc,ra,dec,ra_error_systematic,dec_error_systematic,ra_dec_correlation_systematic,ra_error_random,dec_error_random,ra_dec_correlation_random,g_mag,g_mag_reduced,position_angle_scan,phase_angle,astrometric_outcome_ccd,astrometric_outcome_transit,al_orbit_residual,ac_orbit_residual,obs_rejected_by_fit,x_gaia,y_gaia,z_gaia,g_flux,g_flux_error from gaiadr4.sso_observation where source_id in (%s)"%','.join(map(str,a.source_id)),big=True)
d=d.merge(a[['source_id','number_mp']],on='source_id'); d.to_parquet('cmp.parquet'); print(len(d),d.number_mp.nunique())
print(k[['number_mp','h_state_vector','epoch_state_vector']].to_string()); print(sorted(jn)[:5],len(jn),6051 in jn)
