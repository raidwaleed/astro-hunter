import numpy as np,warnings,sys;warnings.filterwarnings('ignore')
import triceratops.triceratops as tr
t=tr.target(ID=410308061,sectors=np.array([67]),search_radius=2)
s=t.stars;print(s[['ID','Tmag','mass','rad','Teff','plx']+[c for c in s if 'sep' in c]].to_string())
ids=s.ID.astype(int);drop=np.array([i for i in ids if i not in(410308061,1923244057)])
if len(drop):t.remove_star(drop)
for i,v in((410308061,dict(Tmag=11.144,mass=.47,rad=.475,Teff=3420.,plx=23.14)),(1923244057,dict(Tmag=11.61,mass=.43,rad=.435,Teff=3370.,plx=23.24))):
    for k,x in v.items():t.update_star(i,k,x)
try:t.calc_depths(tdepth=500e-6,dilution_corrected=False)
except TypeError as e:print(e);t.calc_depths(tdepth=500e-6)
# all light of the pair is in the aperture: set the shares by hand
s=t.stars;f=np.array([1,10**(-.4*(11.61-11.144))]);f/=f.sum();s['fluxratio']=f;s['tdepth']=1-(1-500e-6-1+f)/f if 0 else 500e-6/f
print(s[['ID','Tmag','fluxratio','tdepth']].to_string())

o=np.loadtxt('phase410.txt');x=o[:,0];rng=np.random.default_rng(3);e=float(np.median(o[:,2]))
eb=np.exp(-.5*(np.abs(x)/.013)**2)
cases={'real':o[:,1],'V 527ppm':1-5.27e-4*np.clip(1-np.abs(x)/.02,0,1)*1.5+rng.normal(0,e,len(x)),'long V 527ppm (0.08 d)':1-5.27e-4*np.clip(1-np.abs(x)/.04,0,1)*1.3+rng.normal(0,e,len(x)),'V 0.6%':1-6e-3*np.clip(1-np.abs(x)/.02,0,1)+rng.normal(0,e,len(x))}
for n,f in cases.items():
    try:
        t.calc_probs(time=x,flux_0=f,flux_err_0=e,P_orb=.8921262,N=100000,parallel=True,verbose=0,exptime=.00694,dilution_corrected=False)
        p=t.probs;q=p.assign(P=p.scenario.str.contains('TP')).groupby('P').prob.sum()
        print('##',n,'| planet',float(q.get(True,0)),'| star pair',float(q.get(False,0)),flush=True)
        g=p.assign(P=p.scenario.str.contains('TP')).copy()
    except Exception as ex:print('##',n,repr(ex)[:150])
