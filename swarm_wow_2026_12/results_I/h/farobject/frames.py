import sys,requests,json
from fit import *
des=sys.argv[1];ylo,yhi=float(sys.argv[2]),float(sys.argv[3])
f=fit(load(des));X=cl(f,150,infl=False)
def track(jds):
    O,tt=obspos(np.array(jds),'W84');return np.array([np.array(predict(x,f['ep'],O,tt)) for x in X]) # clones x 3 x T
if __name__=='__main__':
    jd=np.arange(Time(ylo,format='jyear').jd,Time(yhi,format='jyear').jd,10.);P=track(jd)
    ralo,rahi,delo,dehi=P[:,0].min()-.2,P[:,0].max()+.2,P[:,1].min()-.2,P[:,1].max()+.2
    print('box',ralo,rahi,delo,dehi)
    # NOIRLab
    body={"outfields":["md5sum","archive_filename","ra_center","dec_center","ifilter","exposure","dateobs_center","proc_type","prod_type","instrument","proposal","caldat"],
     "search":[["ra_center",ralo-1.1,rahi+1.1],["dec_center",delo-1.1,dehi+1.1],["exposure",30,2000],["obs_type","object"],["proc_type","instcal"],["prod_type","image"],["caldat",Time(ylo,format='jyear').iso[:10],Time(yhi,format='jyear').iso[:10]]]}
    for _k in range(5):
        try: r=requests.post('https://astroarchive.noirlab.edu/api/adv_search/find/?limit=20000',json=body,timeout=45);print(r.status_code,r.text[:200] if r.status_code!=200 else '');break
        except Exception as ex: print('retry',str(ex)[:60]);import time;time.sleep(3)
    j=[x for x in r.json() if 'md5sum' in x];print('exposures in box',len(j))
    j=[x for x in j if x['dateobs_center']]
    t=Time([x['dateobs_center'].replace('+00:00','').rstrip('Z') for x in j]).jd;P=track(t)
    out=[]
    for k,x in enumerate(j):
        c=np.cos(np.radians(x['dec_center']));dx=(P[:,0,k]-x['ra_center'])*c;dy=P[:,1,k]-x['dec_center']
        fr=((dx**2/1.05**2+dy**2/.95**2)<1).mean() if 'decam' in x['instrument'] else ((abs(dx)<.3)&(abs(dy)<.3)).mean()
        if fr>.3: out.append((x['dateobs_center'][:19],x['instrument'],x['ifilter'][:6],x['exposure'],round(fr,2),x['proposal'],round(P[0,0,k],4),round(P[0,1,k],4),x['md5sum'],x['archive_filename'].split('/')[-1]))
    out.sort();json.dump(out,open(f'frames_{des.replace(" ","")}.json','w'))
    print('covering',len(out));[print(o[:8],o[9]) for o in out[:140]]
