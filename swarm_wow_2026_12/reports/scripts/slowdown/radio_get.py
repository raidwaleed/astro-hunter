import csv,re,subprocess,sys
from concurrent.futures import ThreadPoolExecutor as T
import urllib.parse as U
RA,DE='302.899379','-2.227928'
def q(sql,out): subprocess.run(['curl','-s','-L','-m','35','-o',out,'-G','https://ws.cadc-ccda.hia-iha.nrc-cnrc.gc.ca/argus/sync','--data-urlencode','REQUEST=doQuery','--data-urlencode','LANG=ADQL','--data-urlencode','FORMAT=csv','--data-urlencode','QUERY='+sql])
q("SELECT o.collection,o.observationID,p.time_bounds_lower,a.uri,a.contentLength FROM caom2.Observation o JOIN caom2.Plane p ON o.obsID=p.obsID JOIN caom2.Artifact a ON a.planeID=p.planeID WHERE o.collection IN ('VLASS','RACS') AND INTERSECTS(p.position_bounds,CIRCLE('ICRS',%s,%s,0.002))=1"%(RA,DE),'rad/list.csv')
R=list(csv.DictReader(open('rad/list.csv'))); print(len(R),'files'); 
for r in R: print(r['collection'],r['time_bounds_lower'][:8],r['uri'][-110:],r['contentLength'])
F=[r for r in R if r['uri'].endswith('.fits') and not re.search(r'rms|cat|weight|\.V\.|noise|mean',r['uri'].split('/')[-1],re.I)]
def g(ir):
    i,r=ir; o='rad/%02d.fits'%i; u='https://ws.cadc-ccda.hia-iha.nrc-cnrc.gc.ca/caom2ops/sync?ID=%s&CIRCLE=%s+%s+0.06'%(U.quote(r['uri'],safe=''),RA,DE)
    x=subprocess.run(['curl','-s','-L','-m','35','-o',o,'-w','%{http_code} %{size_download}',u],capture_output=True,text=True).stdout; return o,r['collection'],r['time_bounds_lower'][:8],r['uri'].split('/')[-1][:90],x
with T(4) as p: 
    for x in p.map(g,enumerate(F)): print(*x)
