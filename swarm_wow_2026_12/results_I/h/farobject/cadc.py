import sys,requests,io,pandas as pd
sys.argv=[sys.argv[0]]+sys.argv[1:]
from fit import *
des=sys.argv[1];f=fit(load(des));X=cl(f,200,infl=False)
def track(jds):
    O,tt=obspos(np.array(jds),'W84');return np.array([np.array(predict(x,f['ep'],O,tt)) for x in X])
jd=np.arange(Time(2012.,format='jyear').jd,Time(2026.2,format='jyear').jd,10.);P=track(jd)
A,B,C,D=[round(float(v),4) for v in (P[:,0].min(),P[:,0].max(),P[:,1].max(),P[:,1].min())]
q=f"""select o.collection,o.instrument_name,p.energy_bandpassName as b,p.time_bounds_lower as t0,p.time_exposure as ex,p.productID,o.observationID,p.publisherID,p.position_bounds as pb,p.calibrationLevel as cl
from caom2.Plane p join caom2.Observation o on p.obsID=o.obsID
where o.collection in ('SUBARU','CFHT') and p.dataProductType='image' and p.time_exposure>20
and intersects(p.position_bounds, polygon('ICRS',{A},{D},{B},{D},{B},{C},{A},{C}))=1"""
r=requests.get('https://ws.cadc-ccda.hia-iha.nrc-cnrc.gc.ca/argus/sync',params={'QUERY':q,'LANG':'ADQL','FORMAT':'csv','REQUEST':'doQuery'},timeout=58)
if r.status_code!=200 or 'ERROR' in r.text[:300]: print(r.status_code,r.text[:500]);sys.exit()
open(f'dl/cadc_{des.replace(" ","")}.csv','w').write(r.text);d=pd.read_csv(io.StringIO(r.text));print(len(d),d.groupby(['collection','instrument_name']).size())

def cen(b):
    v=[float(x) for x in str(b).replace('polygon','').replace('circle','').split() if x[0] in '-.0123456789']
    if len(v)<6: return (v+[np.nan]*2)[:2]
    return (min(v[::2])+max(v[::2]))/2,(min(v[1::2])+max(v[1::2]))/2
d['ra'],d['de']=zip(*d.pb.map(cen))
d=d[d.t0.notna()&d.ra.notna()].reset_index(drop=True);t=d.t0.values+2400000.5;P=track(t)
rad={'HSC':.76,'MegaPrime':.6,'SuprimeCam':.27,'WIRCam':.18}
fr=[]
for k in range(len(d)):
    c=np.cos(np.radians(d.de[k]));s=np.hypot((P[:,0,k]-d.ra[k])*c,P[:,1,k]-d.de[k]);fr.append((s<rad.get(str(d.instrument_name[k]).split()[0],.1)).mean())
d['fr']=fr;d['pra'],d['pde']=P[0,0],P[0,1];d['iso']=Time(t,format='jd').iso
c=np.cos(np.radians(P[0,1]));d['sig']=np.hypot(P[:,0].std(0)*c,P[:,1].std(0))*3600
z=d[d.fr>.3].sort_values('t0');z.to_csv(f'cadc_{des.replace(" ","")}.csv',index=False)
print(z[['collection','instrument_name','b','iso','ex','observationID','fr','sig','pra','pde','cl']].to_string(index=False)[:9000])
