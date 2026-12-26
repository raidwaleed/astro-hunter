"""TRICERATOPS for one star.  tic P depth sectors mass rad Teff phasefile runs"""
import numpy as np,warnings,sys;warnings.filterwarnings('ignore')
import triceratops.triceratops as tr
T=int(sys.argv[1]);P,dp=map(float,sys.argv[2:4]);S=np.array([int(x) for x in sys.argv[4].split(',')]);M,R0,Te=map(float,sys.argv[5:8])
t=tr.target(ID=T,sectors=S,search_radius=3)
for k,v in(('mass',M),('rad',R0),('Teff',Te)):t.update_star(T,k,v)
ap=[]
for k in range(len(S)):
    c=np.round(np.asarray(t.pix_coords[k])[0]).astype(int);ap.append(np.array([[c[0]+i,c[1]+j] for i in(-1,0,1) for j in(-1,0,1)]))
t.calc_depths(tdepth=dp,all_ap_pixels=ap);s=t.stars;print(s[s.tdepth>0][['ID','Tmag','sep (arcsec)','fluxratio','tdepth']].to_string())
o=np.loadtxt(sys.argv[8]);Q=[]
for k in range(int(sys.argv[9])):
    t.calc_probs(time=o[:,0],flux_0=o[:,1],flux_err_0=float(np.median(o[:,2])),P_orb=P,N=100000,parallel=True,verbose=0,exptime=.00694)
    p=t.probs;p=p.assign(k=p.scenario.astype(str)+'_'+p.ID.astype(str)).set_index('k').prob.astype(float);Q.append(p);print(k,'FPP',round(float(t.FPP),4),'NFPP',round(float(t.NFPP),4),flush=True)
m=sum(Q)/len(Q);print(m[m>1e-5].round(5).to_string())
