from refit import *
import glob
d=load('dl/1003926.json'); o=parse('C/1951 G2'); n=len(o['tdb'])
print(json.dumps([ (x['name'],x['value'],x['sigma']) for x in d['o']['elements']]))
for k in [-1]+list(range(n)):
    m=np.ones(n,bool); 
    if k>=0: m[k]=False
    oo=dict(tdb=o['tdb'][m],ra=o['ra'][m],de=o['de'][m],E=o['E'][m],code=o['code'][m])
    try:
        F=fit(d,oo,'grav'); a,s,fo=orig(d,F,40); print(k,'used',F['m'].sum(),'/',m.sum(),'rms %.2f orig %.0f +- %.0f open %.2f'%(F['rms'],a,s,fo),np.round(F['r'].reshape(2,-1),1).tolist() if k<0 else '',flush=True)
    except Exception as e: print(k,repr(e)[:100])
