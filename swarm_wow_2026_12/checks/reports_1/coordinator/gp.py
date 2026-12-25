import pandas as pd,numpy as np
S=[('L1',0,[518.05,1188.704]),('L2',1,[914.931,915.107,915.181]),('L6',2,[1533.3])]
for k,i,ts in S:
    d=pd.read_csv(f'raw/g{i}.csv'); t=d.g_obs_time+2455197.5-2457000
    print(k,len(d),'G scatter %.4f'%(1.4826*np.nanmedian(abs(d.g_flux/d.g_flux.median()-1))))
    if k=='L6': t=t+2457000-2400000.5; ts=[58436,58533.8]
    for q in ts:
        for j in np.where(abs(t-q)<(.12 if k!='L6' else 2.5))[0]:
            r=d.iloc[j]; print('  t %.3f'%t[j],' '.join('%s %+.2f+-%.2f%%'%(b,100*(r[b+'_flux']/d[b+'_flux'].median()-1),100*r[b+'_flux_error']/d[b+'_flux'].median()) for b in('g','bp','rp')))
