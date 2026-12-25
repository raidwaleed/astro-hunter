import pandas as pd,numpy as np,re
pd.set_option('display.width',260)
a=pd.read_pickle('master.pkl')
cols=['KIC','EvolSt','Numax','DNu','Mass','e_Mass','Radius','rR','[Fe/H]','[a/Fe]','CN','dCN','vsini','vDP','Alias','lDP','Omega_g','Omega_p','cProt','gProt','std(RV)','pap']
mt=set(map(int,re.findall(r'\b[1-9]\d{6,7}\b',open('pap/1412.3453.txt').read())))
m=a[a.KIC.isin(mt)]; print('Martig in APK3',len(m),'Mass>1.2',(m.Mass>1.2).sum(),'median',m.Mass.median(),'Arich',(m.alphaCat=='Arich').sum())
q=a.Mass.notna()&(a.e_Mass/a.Mass<.12)
print('RC, small DPi and low mass'); s=q&(a.EvolSt=='RC')&(a.Mass<1.6)&(a.vDP<235)&(a.vDP>100); print(a.loc[s,cols].round(3).to_string())
print('RC low mass'); print(a.loc[q&(a.EvolSt=='RC')&(a.Mass<.62)&(a.rR.between(.85,1.15)),cols].round(3).to_string())
# RGB DPi sequence with Li24
r=a[a.lDP.between(40,400)&a.lDn.notna()&(a.lDP<9000)].copy()
r=r.sort_values('lDn'); 
med=[r.lDP[(abs(r.lDn-x)<.4)&r.lM.between(.9,1.4)].median() for x in r.lDn]; r['oDP']=r.lDP-med
print('sigma',1.48*r.oDP.abs().median()); print('Li24 off sequence:'); 
z=r[(r.oDP<-7)|(r.oDP>7)]; print(len(z)); print(z[['KIC','EvolSt','lNu','lDn','lDP','oDP','lq','lM','Mass','rR','[Fe/H]','[a/Fe]','dCN','vsini','Omega_g','Omega_p','pap']].round(3).head(45).to_string())
f=r[(r.Omega_p>3*r.e_Omega_p)&(r.Omega_p<900)]
print('fast env', f.sort_values('Omega_p',ascending=False)[['KIC','lNu','lDn','lDP','oDP','lM','Mass','[Fe/H]','[a/Fe]','dCN','vsini','Omega_g','Omega_p','e_Omega_p','pap']].round(3).head(15).to_string())
print('fast core', r[r.Omega_g<900].sort_values('Omega_g',ascending=False)[['KIC','lNu','lDn','lDP','oDP','lM','Mass','[Fe/H]','[a/Fe]','dCN','vsini','Omega_g','Omega_p','e_Omega_p','pap']].round(3).head(15).to_string())
