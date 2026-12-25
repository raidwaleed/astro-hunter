import requests,sys,numpy as np,fcntl,time
from common import *
from cls2 import classify2
def g(c,cen="'@10'"):
    lk=open(W+'/shared/horizons.lock','w');fcntl.flock(lk,fcntl.LOCK_EX)
    for k in range(6):
        r=requests.get('https://ssd.jpl.nasa.gov/api/horizons.api',params=dict(format='json',COMMAND=c,OBJ_DATA='NO',MAKE_EPHEM='YES',EPHEM_TYPE='VECTORS',CENTER=cen,REF_PLANE='ECLIPTIC',START_TIME="'1600-02-01'",STOP_TIME="'2499-01-01'",STEP_SIZE="'1500 d'",OUT_UNITS='AU-D',VEC_TABLE='2',CSV_FORMAT='YES'),timeout=50)
        if r.status_code==200 and '$$SOE' in r.text: break
        print(r.status_code,r.text[-400:]);time.sleep(4)
    L=r.json()['result'].split('$$SOE')[1].split('$$EOE')[0].strip().splitlines()
    return np.array([[float(x) for x in [l.split(',')[0]]+l.split(',')[2:8]] for l in L])
des,pl=sys.argv[1],sys.argv[2]
A=g(f"'DES={des};'");B=g({'E':"'3'",'V':"'2'",'M':"'4'"}[pl]);n=min(len(A),len(B))
la,a,_=lam_a(A[:n,1:]);lb,_,_=lam_a(B[:n,1:]);d=(la-lb)%360;yr=(A[:n,0]-2461200.5)/365.25
print(des,classify2(d,yr))
f=D+f"cl_{des.replace(' ','')}.npz"
import os
z=np.load(f) if os.path.exists(f) else None
for y in range(-420,471,60):
    i=np.argmin(abs(yr-y));print(int(y),round(d[i],1), None if z is None else round(float(z['d'][np.argmin(abs(z['yr']-yr[i])),0]),1))
r=np.linalg.norm(A[:n,1:4]-B[:n,1:4],axis=1);print('min dist at samples',r.min())
