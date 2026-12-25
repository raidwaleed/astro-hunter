import sys;sys.path.insert(0,'/home/user/astro-hunter/swarm_wow_2026_12')
from tools import *
import io
which=sys.argv[1]
if which=='g':
  q="""select c.source_id,c.best_class_name,c.best_class_score,s.ra,s.dec,s.phot_g_mean_mag as gmag,s.bp_rp,s.parallax,s.parallax_error,s.pmra,s.pmdec from gaiadr3.vari_classifier_result as c join gaiadr3.gaia_source as s on c.source_id=s.source_id where c.best_class_name in ('CV','SYST','RCB') and s.phot_g_mean_mag < 16.5"""
  d=gaia(q,big=True);d.to_csv('gaia_cvsyst.csv',index=False);print(d.best_class_name.value_counts())
else:
  import requests
  for src,cols,extra,o in [('B/cb/cbdata','','','rk'),('J/ApJS/240/21/table1','','','akras'),('B/vsx/vsx','',{'Type':'ZAND*'},'vsxzand'),('B/vsx/vsx','',{'Type':'*NL*','max':'<16.5'},'vsxnl'),('B/vsx/vsx','',{'Type':'*CV*','max':'<16.5'},'vsxcv'),('B/vsx/vsx','',{'Type':'UG*','min':'<16.8'},'vsxug'),('B/vsx/vsx','',{'Type':'N*','min':'<17'},'vsxn')]:
    try:
      b=get('https://vizier.cfa.harvard.edu/viz-bin/asu-tsv',{'-source':src,'-out.max':'20000','-out.all':'','-out.add':'_RAJ,_DEJ',**(extra or {})},host='vizier',timeout=60,tries=2).decode('utf8','replace')
      open(o+'.tsv','w').write(b);L=[l for l in b.splitlines() if l and l[0]!='#'];print(o,len(L),L[:1],L[3:5])
    except Exception as e:print(o,repr(e)[:200])
