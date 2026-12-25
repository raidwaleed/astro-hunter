import sys,requests; sys.path.insert(0,'/home/user/astro-hunter/swarm_wow_2026_12'); from tools import *
r=pd.read_csv('ztfstat.csv').set_index('source_id')
H=UA
for s in [506347305284704896,430940392672798976,3119733165713513088,1861652994654889856,1817026669528976768,1284013458488521216,6213270870612138880]:
    x=r.loc[s]; print('##',s,x.ra,x.dec,flush=True)
    for n,u,p in [('vsx','https://vsx.aavso.org/index.php',dict(view='api.list',ra=x.ra,dec=x.dec,radius=0.002,format='json')),
      ('simbad','https://simbad.cds.unistra.fr/simbad/sim-tap/sync',dict(request='doQuery',lang='adql',format='csv',query=f"select main_id,otype from basic where contains(point('ICRS',ra,dec),circle('ICRS',{x.ra},{x.dec},0.0012))=1")),
      ('alerce','https://api.alerce.online/ztf/v1/objects',dict(ra=x.ra,dec=x.dec,radius=2))]:
        try:
            q=requests.get(u,params=p,timeout=12,headers=H); t=q.text
            if n=='alerce' and q.ok: t=str([(i['oid'],i['ndet'],i['class'],i['classifier']) for i in q.json()['items']])
            print(n,q.status_code,t[:350].replace('\n',' | '),flush=True)
        except Exception as e: print(n,'FAIL',repr(e)[:100],flush=True)
