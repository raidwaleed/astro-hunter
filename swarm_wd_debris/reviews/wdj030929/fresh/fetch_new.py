from fetch import *
def newlist():
    old={Path(r['path']).stem[:-2] for r in csv.DictReader(open('../wise/exposures.csv'))}
    assert len(old)==154
    for year in [2015,2020,2016,2021,2017,2022,2010,2023,2024]:
        for month in [5,11]:
            ep=f'{year}-{month:02d}'
            lim=12 if year in (2010,2023,2024) else (16 if ep=='2022-05' else 10)
            pool=sorted((d[1][0],k) for k,d in rows.items() if len(d)==2 and d[1][1]==ep and k not in old and d[1][0]<(0.43 if year in (2010,2023,2024) else .35))
            for distance,k in pool[:lim]:
                url=base+k[4:6]+'/'+k[:6]+'/'+k[6:]+'/'+k+'-w1-int-1b.fits'+tail
                yield ('raw/'+k+'-1.fits',ep,1,rows[k][1][2],url)
if __name__=='__main__':
    opts=list(newlist())
    assert len(set(t[0] for t in opts))==len(opts)
    with open('exposures.csv','w') as h:
        w=csv.writer(h);w.writerow(['path','season','band','mjd','url']);w.writerows(opts)
    print('requested',len(opts),flush=True)
    if '--fetch' in sys.argv:
        with ThreadPoolExecutor(5) as pool:
            for pair,val in zip(opts,pool.map(get,opts)):
                print(pair[0],pair[1],val,flush=True)

