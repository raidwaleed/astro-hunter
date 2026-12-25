from scan import *
def tq(col,vals):
    q={"service":"Mast.Catalogs.Filtered.Tic","format":"json","params":{"columns":"ID,GAIA,Tmag,rad,mass,Teff,ra,dec","filters":[{"paramName":col,"values":[str(x) for x in vals]}]},"pagesize":2000}
    for k in range(3):
        try:
            j=requests.post('https://mast.stsci.edu/api/v0/invoke',data={'request':json.dumps(q)},timeout=45).json()
            if j.get('status')=='COMPLETE': return j['data']
        except Exception as e: print(repr(e)[:80],flush=True)
    return []
d=pd.read_csv('ranked.csv')
s=d[(d.R1<40)&(d.R1<.45*d.rp)&(d.amp>400)&(d.significance>20)&(d.k1>8)&(d.dphi<.03)&(d.g<12)].copy()
print(len(s),(s.period>12).sum(),((s.period>12)&(s.amp>1500)).sum())
t0=time.time();K=json.load(open('known_tics.json'))
kid=list(K);kk=[]
hi=s[(s.period>12)&(s.amp>1500)].sort_values('amp',ascending=False).head(500);lo=s[(s.period>50)&(s.eccentricity>.65)].head(150)
sel=pd.concat([hi,lo]).drop_duplicates('source_id');ids=sel.source_id.tolist()
jobs=[('ID',kid[i:i+150]) for i in range(0,len(kid),150)]+[('GAIA',ids[i:i+100]) for i in range(0,len(ids),100)]
with ThreadPoolExecutor(5) as ex: res=list(ex.map(lambda j:tq(*j),jobs))
print([len(r) for r in res],time.time()-t0)
rows=[x for r in res for x in r];g={}
for x in rows:
    if x.get('GAIA'): g[int(x['GAIA'])]=x
al=d[d.source_id.isin(g)].copy()
for c,k in (('tic','ID'),('Tmag','Tmag'),('Rtic','rad')): al[c]=[g[i][k] for i in al.source_id]
al['tic']=al.tic.astype(int);al['known']=[';'.join(K.get(str(t),[])) for t in al.tic]
al.to_csv('sel.csv',index=False)
k=al[al.known!=''];print(len(al),len(k));print(k[['tic','period','eccentricity','amp','dphi','significance','known']].to_string())
