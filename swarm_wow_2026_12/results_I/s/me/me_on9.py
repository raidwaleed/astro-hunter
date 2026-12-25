import requests,numpy as np,sys
def vec(c,a,b):
    q=requests.get('https://ssd.jpl.nasa.gov/api/horizons.api',params=dict(format='text',COMMAND=f"'{c}'",OBJ_DATA='NO',EPHEM_TYPE='VECTORS',CENTER="'@10'",REF_PLANE='ECLIPTIC',START_TIME=f"'{a}'",STOP_TIME=f"'{b}'",STEP_SIZE="'30d'",VEC_TABLE="'2'",OUT_UNITS="'AU-D'",CSV_FORMAT='YES'),timeout=60).text
    if '$$SOE' not in q: print(q[-600:]); sys.exit()
    return np.array([[float(x) for i,x in enumerate(l.split(',')) if i in(0,2,3,4,5,6,7)] for l in q.split('$$SOE')[1].split('$$EOE')[0].strip().splitlines()])
def el(v,mu=0.00029591220828559):
    r,w=v[:,1:4],v[:,4:7]; R=np.linalg.norm(r,axis=1); a=1/(2/R-(w**2).sum(1)/mu); h=np.cross(r,w); E=np.cross(w,h)/mu-r/R[:,None]; e=np.linalg.norm(E,axis=1)
    ec=(1-R/a)/e; es=(r*w).sum(1)/np.sqrt(mu*a)/e; ea=np.arctan2(es,ec); M=ea-e*np.sin(ea)
    Om=np.arctan2(h[:,0],-h[:,1]); n=np.c_[np.cos(Om),np.sin(Om),0*Om]; H=h/np.linalg.norm(h,axis=1)[:,None]
    om=np.arctan2((np.cross(n,E)*H).sum(1),(n*E).sum(1)); return a,(Om+om+M)
for d in ('2025 ON9','2024 WA14'):
    A,B='1605-01-01','2495-01-01'; v=vec(f'DES={d};',A,B); m=vec('499',A,B); n=min(len(v),len(m)); a,l=el(v[:n]); am,lm=el(m[:n])
    dl=np.degrees(np.unwrap(l-lm)); dl-=360*np.round(dl[np.argmin(abs(m[:n,0]-2461400))]/360); yr=2000+(m[:n,0]-2451545)/365.25
    print(d,'lon rel Mars: min %.1f max %.1f'%(dl.min(),dl.max()),'at',yr[dl.argmin()].round(),yr[dl.argmax()].round())
    k=max(1,n//18); print([(int(y),round(float(x)),round(float(z-b),5)) for y,x,z,b in list(zip(yr,dl,a,am))[::k]])
