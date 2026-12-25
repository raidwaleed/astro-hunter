exec(open('ana.py').read().split("for k,(s,sl,b,v)")[0])
e=q[(q.sol>112)&(q.sol<145)&q.south]
for sl,b,v,t in((245.9,-38.5,56.2,'D'),(252.5,-37.5,57,'P128'),(251,-37.5,60,'P128v60'),(254.8,-43.5,57,'IFR/FOR')):
    m=(sep(e.scl,e.bet,sl,b)<2.5)&(abs(e.vg/v-1)<.05); c=e[m]; bins=np.arange(114,143,1); h=np.histogram(c.sol,bins)[0]; T=np.histogram(e.sol,bins)[0]
    print(t,'sol',bins[0],'+1:',h); print('   per10k',np.round(h/T*1e4).astype(int))
c=e[(sep(e.scl,e.bet,252.5,-37.5)<3)&(e.vg.between(53,61))&e.sol.between(126.5,130.5)]
print('P128',len(c),c[['ra','de','scl','bet','vg','q','e','i','peri','node','sol']].median().round(2).to_dict(),c.yr.value_counts().sort_index().to_dict(),c.utc.dt.date.value_counts().head(5).to_dict(),c.code.value_counts().to_dict())
c2=e[(sep(e.scl,e.bet,245.9,-38.5)<2.5)&(abs(e.vg/56.2-1)<.06)&e.sol.between(130.3,135.3)]
print('D',len(c2),c2[['ra','de','scl','bet','vg','q','e','i','peri','node','sol']].median().round(2).to_dict())
# centroid tracking: densest cell radius 2.5 in region per 1 deg of sol, excess vs smooth
G=[(x,y) for x in np.arange(236,262,1.) for y in np.arange(-46,-29,1.)]
for y0 in(None,2024,2025,2026):
  print('year',y0)
  for s in np.arange(120,140,2):
    f=e[(abs(e.sol-s)<1)&e.vg.between(53.5,59.5)]; f=f if y0 is None else f[f.yr==y0]
    if len(f)<20: continue
    N=np.array([(sep(f.scl,f.bet,a,bb)<2).sum() for a,bb in G]); o=N.argsort()[::-1]; top=G[o[0]]; oth=[i for i in o if sep(*G[i],*top)>4.5][0]
    print(s,'n',len(f),'top',top,N[o[0]],'2nd',G[oth],N[oth],'median cell',np.median(N))
