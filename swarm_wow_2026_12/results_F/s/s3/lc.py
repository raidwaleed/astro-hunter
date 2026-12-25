import json,sys,numpy as np,pandas as pd
pd.set_option('display.width',250,'display.max_rows',200)
for i in ['170587117094174806','170587117029687466','170560739634315315']:
    d=pd.DataFrame(json.load(open(f'sources_{i}.json'))); d.columns=[c[2:] if c[:2] in('r:','f:') else c for c in d]
    d=d.sort_values('midpointMjdTai'); ra0,de0=d.ra.median(),d.dec.median()
    d['dx']=(d.ra-ra0)*np.cos(np.radians(de0))*3600; d['dy']=(d.dec-de0)*3600; d['ex']=d.raErr*3600;d['ey']=d.decErr*3600
    d['mjd']=d.midpointMjdTai.round(3); d['mag']=(31.4-2.5*np.log10(d.psfFlux.clip(1))).round(2)
    print(i,ra0,de0); print(d[['mjd','band','psfFlux','psfFluxErr','mag','templateFlux','templateFluxErr','scienceFlux','dx','dy','ex','ey','snr','reliability','extendedness','visit','templateMjdMin','templateMjdMax']].round(3).to_string(index=False))
    f=pd.DataFrame(json.load(open(f'fp_{i}.json'))); f.columns=[c[2:] for c in f]
    f=f.sort_values('midpointMjdTai');print('FP',len(f),f.midpointMjdTai.min(),f.midpointMjdTai.max())
    f['n']=f.midpointMjdTai.round(0)
    for (n,b),g in f.groupby(['n','band']):
        w=1/g.psfFluxErr**2; F=(g.psfFlux*w).sum()/w.sum(); print(int(n),b,len(g),round(F),round(w.sum()**-.5),round(31.4-2.5*np.log10(max(F,1)),2),end='; ')
    print()
    d.to_pickle(f'd_{i}.pkl')
o=json.load(open('objects_170587117094174806.json'));print(o)
