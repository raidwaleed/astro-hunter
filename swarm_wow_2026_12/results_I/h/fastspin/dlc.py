import sys,time; sys.path.insert(0,'/home/user/astro-hunter/swarm_wow_2026_12')
from tools import *
f=pd.read_csv('lcdbfast.csv'); L=pd.read_csv('lcdb.csv'); n=pd.read_csv('null.csv')
fast=list(f.number_mp)+[491384,566130,158412,240070,676624,673606,557484,455213,60716,335433]
fast=sorted(set(fast))
s=gaia(f"select source_id,number_mp,denomination,n_observations,spin_period from gaiadr4.sso_source where number_mp in ({','.join(map(str,fast))})"); s.to_csv('src_fast.csv',index=False); print(len(s)); print(s[s.number_mp.isin([491384,566130,158412,240070,676624,673606,557484,455213,60716,335433])])
def pull(ids,big=True):
    c=",".join(f"min({k}) as {k}" for k in "g_mag,g_flux,g_flux_error,g_mag_reduced,phase_angle,ra,dec,x_gaia,y_gaia,z_gaia,level_of_confidence".split(","))
    return gaia(f"select source_id,transit_id,avg(epoch) as epoch,count(*) as nccd,{c} from gaiadr4.sso_observation where source_id in ({','.join(map(str,ids))}) group by source_id,transit_id",big=big)
if __name__=='__main__':
    t=time.time(); x=pull(s.source_id); print(time.time()-t,len(x)); x.to_parquet('obs_fast.parquet'); print(x.head().to_string())
