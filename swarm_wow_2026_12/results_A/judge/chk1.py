# judge's own check of the three mono leads: Gaia epoch photometry, ephemeris, transit depth from pixels
import numpy as np,pandas as pd,io
R='../refute_A0/'
def ep(g):
    d=pd.read_csv(io.BytesIO(open(f'{R}ep/{g}_EPOCH_PHOTOMETRY.zip','rb').read())); d['t']=d.g_obs_time-1802.5
    for b in ('g','bp','rp'): m=np.nanmedian(d[b+'_flux']); d['d'+b]=(d[b+'_flux']/m-1)*100; d['e'+b]=d[b+'_flux_error']/m*100
    return d.sort_values('t')
c=['t','dg','eg','dbp','ebp','drp','erp']
for nm,g in (('253137685',6061439039372024320),('401319657',6160407798952103936),('324851034',5815798864595126912)):
    d=ep(g); print('\n==',nm,'visits',len(d),'robust G scatter %.2f%%'%(1.48*np.nanmedian(abs(d.dg))), 'span',round(d.t.min(),1),round(d.t.max(),1)); print(d.sort_values('dg').head(8)[c].round(3).to_string(index=False))
    if nm=='253137685':
        T=np.array([1607.948,2320.554,4081.110,4123.030]); P0=41.918; n=np.round((T-T[0])/P0); p=np.polyfit(n,T,1); print('linear fit P %.5f'%p[0],'epochs',n,'resid min',np.round((T-np.polyval(p,n))*1440,1)); 
        for q in (518.050,1188.704): k=np.round((q-p[1])/p[0]); print('Gaia',q,'hours from mid-transit %.2f'%((q-p[1]-k*p[0])*24))
        ph=((d.t-p[1]+p[0]/2)%p[0]-p[0]/2)*24; x=d[abs(ph)<8].assign(h=ph[abs(ph)<8]); print(x.sort_values('h')[['h']+c].round(3).to_string(index=False))
        for nx in (61,65,66,67,68,69,70): print('next',nx,'BJD %.3f'%(2457000+p[1]+nx*p[0]),end=' ')
    if nm=='401319657':
        m=abs(d.t-915.05)<3; print(d[m][c].round(3).to_string(index=False)); print('D',3050.029-915.02)
