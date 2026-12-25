import pandas as pd,numpy as np,glob,re
a=pd.read_pickle('cat/apk3_0.pkl')
num=['Numax','DNu','Mass','e_Mass','Radius','e_Radius','Teff','[Fe/H]','[a/Fe]','[C/Fe]','[N/Fe]','InvRGaia','e_InvRGaia','vsini','loggSpec','loggSeis']
for c in num: a[c]=pd.to_numeric(a[c],errors='coerce')
a.loc[a['[C/Fe]']<-5,'[C/Fe]']=np.nan; a.loc[a['[N/Fe]']<-5,'[N/Fe]']=np.nan
a['CN']=a['[C/Fe]']-a['[N/Fe]']
for c in('EvolSt','CatTab','alphaCat'): a[c]=a[c].str.strip()
v=pd.read_pickle('cat/vrard_0.pkl')[['KIC','DPi1','e_DPi1','q','M','Alias','Measure']].rename(columns=dict(DPi1='vDP',e_DPi1='e_vDP',q='vq',M='vM'))
y=pd.read_pickle('cat/yu18_0.pkl')[['KIC','numax','Delnu','A','Width','RGBcorM','ClcorM','Phase','Kpmag']].rename(columns=dict(numax='yNu',Delnu='yDn'))
c=pd.read_pickle('cat/ceil_0.pkl')[['KIC','Prot','Vsini','Crowding']].rename(columns=dict(Prot='cProt',Vsini='cV'))
g=pd.read_pickle('cat/gaulme_0.pkl')[['KIC','Prot','std(RV)','visl1','Flgact/osc']].rename(columns=dict(Prot='gProt'))
g2=pd.read_pickle('cat/gehan_0.pkl')[['KIC','dnurot','DPi1']].rename(columns=dict(DPi1='gDP'))
L=pd.read_csv('zen/li24.csv',sep=';'); L=L.rename(columns=dict(delta_Pi='lDP',q='lq',delta_nu='lDn',numax='lNu',mass='lM',inclination='linc'))[['KIC','lNu','lDn','lDP','e_delta_Pi','lq','Omega_g','e_Omega_g','Omega_p','e_Omega_p','lM','linc','epsilon_g','f_shift','ruwe']]
print('Li24 rows',len(L))
for d in(v,y,c,g,g2,L):
    d=d.drop_duplicates('KIC'); d['KIC']=d.KIC.astype(int); a=a.merge(d,on='KIC',how='outer' if d is L or 'DLX' in d else 'left')
# known names in papers
K={}
for f in glob.glob('pap/*.txt'):
    for k in set(re.findall(r'\b[1-9]\d{6,7}\b',open(f,errors='replace').read())): K.setdefault(int(k),[]).append(f[4:14])
a['pap']=a.KIC.map(lambda k:','.join(K.get(k,[])))
ok=a.Mass.notna()&(a.e_Mass/a.Mass<.15)&a.CN.notna()
# expected C/N as function of mass, feh, state from alpha-poor (quadratic)
a['dCN']=np.nan
for st in('RGB','RC'):
    s=ok&(a.EvolSt==st)&(a.alphaCat=='Apoor')&a.loggSpec.between(2 if st=='RC' else 1.8,3.4 if st=='RC' else 3.1)
    X=lambda d:np.c_[np.ones(len(d)),np.log10(d.Mass),np.log10(d.Mass)**2,np.log10(d.Mass)**3,d['[Fe/H]'],d['[Fe/H]']**2,np.log10(d.Mass)*d['[Fe/H]']]
    m=s.copy()
    for _ in range(6):
        w=np.linalg.lstsq(X(a[m]),a.CN[m],rcond=None)[0]; r=a.CN-X(a)@w; sg=1.48*np.nanmedian(abs(r[s])); m=s&(abs(r)<3*sg)
    a.loc[a.EvolSt==st,'dCN']=(r/sg)[a.EvolSt==st]; print(st,'CN scatter',sg,s.sum())
a['rR']=a.Radius*a.InvRGaia; 
a.to_pickle('master.pkl')
