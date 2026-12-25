from scan import *
def inv(service,params):
    q={"service":service,"format":"json","params":params,"pagesize":2000}
    for k in range(3):
        try:
            j=requests.post('https://mast.stsci.edu/api/v0/invoke',data={'request':json.dumps(q)},timeout=40).json()
            if j.get('status')=='COMPLETE': return j['data']
        except Exception as e: pass
    return None
d=pd.read_csv('ranked.csv');K=json.load(open('known_tics.json'));kid=list(K);t0=time.time()
ex=ThreadPoolExecutor(4)
k=pd.read_csv('ctrl.csv')
s=d[(d.R1<40)&(d.R1<.4*d.rp)&(d.significance>20)&(d.k1>8)&(d.dphi<.03)&(d.g<12)]
done=set(pd.read_csv('targ.csv').source_id);hi=d[(d.R1<45)&(d.R1<.45*d.rp)&(d.significance>16)&(d.k1>10)&(d.dphi<.02)&(d.g<12)&(d.period>20)&(d.period<250)&(d.amp>2500)&~d.source_id.isin(done)].copy();print(len(hi));hi=hi.sort_values('fm',ascending=False).head(300)
lo=hi.head(0)
sel=pd.concat([hi,lo]).drop_duplicates('source_id');sel=sel[~sel.source_id.isin(k.source_id)].copy()
def one(x):
    r=inv("Mast.Catalogs.Tic.Cone",{"ra":x[0],"dec":x[1],"radius":0.018})
    if r is None: return None
    r=[y for y in r if str(y.get('GAIA'))==str(x[2])] or sorted([y for y in r if y.get('Tmag') and abs(y['Tmag']-x[3])<1],key=lambda y:y['dstArcSec'])
    return r[0] if r else {}
o=list(ex.map(one,sel[['ra','dec','source_id','g']].itertuples(index=False)))
print('cone fail',sum(x is None for x in o),'nomatch',sum(x=={} for x in o),round(time.time()-t0))
for c,n in (('tic','ID'),('Tmag','Tmag'),('Rtic','rad')): sel[c]=[(x or {}).get(n) for x in o]
sel=sel[sel.tic.notna()];sel['tic']=sel.tic.astype(int);sel.to_csv('targ3.csv',index=False);print(len(sel),sel[['period','eccentricity','amp']].describe().to_string())
