import numpy as np,warnings,sys;warnings.filterwarnings('ignore')
import triceratops.triceratops as tr
t=tr.target(ID=276217653,sectors=np.array([65,102,103]),search_radius=3)
s=t.stars;print(len(s),'stars;',s[['ID','Tmag','mass','rad','Teff','plx']].head(4).to_string())
t.update_star(276217653,'mass',.49);t.update_star(276217653,'rad',.496);t.update_star(276217653,'Teff',3580.)
ap=[]
for k in range(3):
    c=np.round(np.asarray(t.pix_coords[k])[0]).astype(int);ap.append(np.array([[c[0]+i,c[1]+j] for i in(-1,0,1) for j in(-1,0,1)]))
t.calc_depths(tdepth=4.4e-3,all_ap_pixels=ap)
s=t.stars;print(s[s.tdepth>0][['ID','Tmag','sep (arcsec)','fluxratio','tdepth']].to_string() if 'sep (arcsec)' in s else s[s.tdepth>0].to_string())
o=np.loadtxt('phase276.txt');R=[]
for k in range(int(sys.argv[1])):
    t.calc_probs(time=o[:,0],flux_0=o[:,1],flux_err_0=float(np.median(o[:,2])),P_orb=3.233186,N=100000,parallel=True,verbose=0,exptime=.00694)
    p=t.probs;p=p.assign(k=p.scenario.astype(str)+'_'+p.ID.astype(str)).set_index('k').prob.astype(float);R.append(p)
    print(k,'FPP',round(float(t.FPP),4),'NFPP',round(float(t.NFPP),4),flush=True)
m=sum(R)/len(R);print(m[m>.0005].round(4).to_string())
