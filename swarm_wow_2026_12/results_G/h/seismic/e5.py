import os,sys; os.environ['WOW_WORK']='/tmp/claude-0/s/552795760201/scratchpad/wow'; sys.path.insert(0,'/home/user/astro-hunter/swarm_wow_2026_12')
from tools import *; import pandas as pd
g=gaia("select source_id,parallax,parallax_error,ruwe from gaiadr3.gaia_source where source_id in (2052545186930924800,2082162108874588672,2135043159268779648)").set_index('source_id')
m=pd.read_pickle('master.pkl'); m=m[m.GaiaDR3.notna()].drop_duplicates('KIC').set_index('KIC')
for k,(i,p) in {2442382:(2052545186930924800,.80637),8845313:(2082162108874588672,.633878),11615984:(2135043159268779648,.261615)}.items():
    r=m.loc[k]; p3=g.parallax[i]
    for z in(0,.03):
        R=1/r.InvRGaia*(p3+.03)/(p+z); print(k,'dr3 plx',p3,'dr4',p,'zp',z,'R_dr3 %.2f R_dr4 %.2f Rseis %.2f'%(1/r.InvRGaia,R,r.Radius),'M(numax,R) %.2f M(dnu,R) %.2f'%(r.Numax/3076*R**2*(r.Teff/5772)**.5,(r.DNu/135.146)**2*R**3),'Mseis',r.Mass)
