# clones from JPL covariance: heliocentric elements -> barycentric states
import numpy as np;from net import *;from bary import *
def draw(des,n,seed=1):
    o=cov(des)['orbit'];c=o['covariance'];ep=float(c['epoch'])
    d={x['name']:float(x['value']) for x in c['elements']}
    lab=c['labels'];C=np.array(c['data'],float)
    mu=[]
    for l in lab: mu.append({'e':d.get('e'),'q':d.get('q'),'tp':d.get('tp'),'node':d.get('om',d.get('node')),'peri':d.get('w',d.get('peri')),'i':d.get('i')}[l.split(' ')[0]])
    r=np.random.default_rng(seed);X=np.vstack([mu,r.multivariate_normal(mu,C,size=n-1,method='eigh')]) if n>1 else np.array([mu])
    g={l.split(' ')[0]:X[:,j] for j,l in enumerate(lab)}
    s=planets(ep);S=np.array(s[0])
    ok=(g['e']<1)&(g['e']>0);g={k:v[ok] for k,v in g.items()}
    R,V=el2rv(g['q'],g['e'],*np.radians([g['i'],g['node'],g['peri']]),ep-g['tp'])
    return ep,np.array(s),(R+S[:3,None]).T,(V+S[3:,None]).T,ok.mean()
