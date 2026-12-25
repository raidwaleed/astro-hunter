import pandas as pd,numpy as np
pd.set_option('display.width',200)
p=pd.read_pickle('pop2.pkl'); c=[c for c in p.columns if c in('GaiaDR3','source_id','parallax','parallax_error','pmra','pmdec','ruwe_x','ruwe_y','phot_g_mean_mag','bp_rp','radial_velocity','radial_velocity_error','rv_nb_transits','rv_renormalised_gof','vbroad','orb')]
print(p[p.KIC==2442382][c].T)
for n in('gehan','kusz23'):
    d=pd.read_pickle(f'cat/{n}_0.pkl'); print(n,d[d.KIC==2442382].iloc[:,:14].to_string())
    if False:
        d=d.merge(pd.read_pickle('master.pkl')[['KIC','Mass','DNu']],on='KIC'); D=[x for x in d.columns if x.startswith('DNu')]; print(d[(d.DPi1>92)&(d.Mass<1.45)][['KIC','DPi1','Mass']+D].to_string())
t=p[p.phot_g_mean_mag.between(12.7,13.0)&(p.alphaCat=='Apoor')&~p.orb]; print('RV err pct 16 50 84 95 99',np.nanpercentile(t.radial_velocity_error,[16,50,84,95,99]),'gof 50 84 95 99',np.nanpercentile(t.rv_renormalised_gof,[50,84,95,99]),len(t))
from ps import *; from dpi import *
t_,y_=load(2442382,win=2.0); h=len(t_)//2
for nme,(tt,yy) in dict(first=(t_[:h],y_[:h]),second=(t_[h:],y_[h:])).items():
    f,pw=psd(tt,yy,70,283); D,ac=meas_dnu(f,pw,219.,16.11); D2,e,al=eps_fit(f,pw,219.,D); g=np.arange(60,130,.05); s=stretch(f,pw,219.,D2,e-.02,al,g,q=.16); print(nme,D,g[s.argmax()],round(s.max(),1),'max at 85-89:',s[(g>85)&(g<89)].max(),flush=True)
