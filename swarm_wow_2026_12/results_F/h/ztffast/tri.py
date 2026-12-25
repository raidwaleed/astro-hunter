import pandas as pd,json,os
h=pd.read_csv('hits.csv');h=h[h.Shi>0.8*h.Stop]
C=json.load(open('vsx.json'));g=pd.read_csv('gaia_st.csv').drop_duplicates('source_id').set_index('source_id').frequency
n=0
for r in h.sort_values('Shi',ascending=False).itertuples():
    c=C.get(str(r.sid)); 
    if c and any('P=' in x and 'P=-' not in x for x in c): n+=1; continue
    print(r.sid,f'{r.ra:.4f} {r.dec:+.4f} G{r.G:.1f} c{r.bprp:.2f} M{r.MG:.1f} ex{r.ex:.0f} P={r.Phi:.4f} S={r.Shi:.0f} g{r.Pg:.0f} r{r.Pr:.0f} Ptop{r.Ptop:.1f}/{r.Stop:.0f} gaiaP={1440/g.get(r.sid,float("nan")):.2f}','?' if c is None else ('noVSX' if c==[] else ''), ' '.join(x[4:40] for x in (c or [])))
print('known with period',n,len(C))
