import sys;sys.path.insert(0,'.')
from score import *
idx={}
for f in sorted(glob.glob('*.jsonl')):
    if os.path.exists(f):
        for l in open(f):
            r=json.loads(l);idx[r.get('id')]=r
for i in sys.argv[1:]:
    r=idx[i];d=good(pd.read_csv(f'lc/{i}.csv.gz'));d['yr']=1900+(d.date_jd-2415020.5)/365.25
    print(i,r['name'],r['type'],r['ra'],r['dec'],'std',r['stdmag'],'col',r['color'],'vmag',r['vmag'],len(d))
    d['b']=(d.yr//3*3).astype(int)
    print(d.groupby('b').agg(n=('yr','size'),med=('magcal_magdep','median'),lo=('magcal_magdep','min'),hi=('magcal_magdep','max'),off=('off','median'),lim=('limiting_mag_local','median'),ser=('series',lambda x:','.join(sorted(set(x))[:6]))).round(2).to_string())
