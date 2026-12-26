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
o=np.loadtxt('phase410.txt');R=[]
for k in range(int(sys.argv[1])):
    t.calc_probs(time=o[:,0],flux_0=o[:,1],flux_err_0=float(np.median(o[:,2])),P_orb=.8921262,N=100000,parallel=True,verbose=0,exptime=.00694,dilution_corrected=False)
    p=t.probs;p=p.assign(k=p.scenario.astype(str)+'_'+p.ID.astype(str)).set_index('k').prob.astype(float);R.append(p)
    print(k,'FPP',round(float(t.FPP),4),'NFPP',round(float(t.NFPP),4),flush=True)
m=sum(R)/len(R);print(m.round(4).to_string())
pl=m[[('TP' in x or 'TTP' in x) for x in m.index]].sum();print('planet round either star',pl)
rv=[x for x in m.index if x.startswith(('EB_','EBx2P_','NEB_','NEBx2P_'))];q=m.drop(rv);print('with Gaia RV excluding EB on A or B:',q[[('TP' in x) for x in q.index]].sum()/q.sum())
