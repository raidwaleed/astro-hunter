import pickle,numpy as np,pandas as pd
C,W=pickle.load(open('C.pkl','rb'));S=pd.read_csv('src.csv').set_index('source_id')
from numpy import exp
bpw=np.linspace(330,680,300);rpw=np.linspace(630,1050,300)
B=lambda l,T:l**-4./(np.exp(1.4388e7/l/T)-1)
vega=lambda w:B(w,9700.).mean()
col=lambda T:-2.5*np.log10(B(bpw,T).mean()/B(rpw,T).mean())+2.5*np.log10(vega(bpw)/vega(rpw))
TT=np.geomspace(3000,60000,600);cc=np.array([col(T) for T in TT])
nb=pd.read_csv('nb.csv')
for s,(a,b) in W.items():
    g=C[s];r=S.loc[s];i=(g.mjd>=a)&(g.mjd<=b);o=~i&((g.mjd<a-60)|(g.mjd>b+250))
    if s==2177632840950804352: continue
    q={x:g[x+'_mag'][o].median() for x in('g','bp','rp')}
    pk=g[i].sort_values('dg').head(3);D={x:-(pk[x+'_mag'].mean()-q[x]) for x in q};f={x:10**(.4*D[x])-1 for x in D}
    es=.0035/f['bp']*np.sqrt(2/3)*1.086*1.5
    ec=(q['bp']-q['rp'])-2.5*np.log10(f['bp']/f['rp']);ec0=ec-r.ag*.5;T=np.interp(-ec0,-cc[::1],TT) if ec0<cc[0] else 0
    MG=q['g']+5*np.log10(r.parallax/100)-r.ag
    n=nb[(nb.t==s)&(nb.source_id!=s)&(nb.d<12)]
    print(s,'dBP %.0f dG %.0f dRP %.0f'%(1e3*D['bp'],1e3*D['g'],1e3*D['rp']),'excess G %.2f BP-RP %.2f+-%.2f T_bb~%.0f | star MG %.2f excess MG %.2f'%(q['g']-2.5*np.log10(f['g']),ec,es,T,MG,MG-2.5*np.log10(f['g'])),'nbr<12":',[(round(x.d,1),round(x.g,1)) for x in n.itertuples()][:4])
    print('   LC',[(int(m),int(round(x))) for m,x in zip(g.mjd,g.dg) if a-200<m<b+350])
