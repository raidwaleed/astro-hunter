import pandas as pd,numpy as np
pd.set_option('display.width',260)
a=pd.read_pickle('master.pkl')
cols=['KIC','EvolSt','CatTab','Kpmag','Numax','DNu','Mass','e_Mass','Radius','rR','[Fe/H]','[a/Fe]','CN','dCN','vsini','vDP','lDP','Omega_g','Omega_p','e_Omega_p','cProt','gProt','std(RV)','pap']
q=a.Mass.notna()&(a.e_Mass/a.Mass<.12)
al=q&(a.alphaCat=='Arich')
print('arich good',al.sum(),'M>1.4:',(al&(a.Mass>1.4)).sum(),'M>1.8',(al&(a.Mass>1.8)).sum())
s=al&(a.Mass>1.35)&((a.vsini>3.5)|a.cProt.notna()|a.gProt.notna()|(a.Omega_p>4*a.e_Omega_p))
print(a.loc[s,cols].sort_values('Mass').round(3).to_string())
print('--- arich M>1.8'); print(a.loc[al&(a.Mass>1.8)&~s,cols].round(3).to_string())
