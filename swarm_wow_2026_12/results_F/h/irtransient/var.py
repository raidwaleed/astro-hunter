import requests,numpy as np,pandas as pd,time
from hec import hec
from scipy.spatial import cKDTree
xyz=lambda a,d:np.c_[np.cos(np.radians(d))*np.cos(np.radians(a)),np.cos(np.radians(d))*np.sin(np.radians(a)),np.sin(np.radians(d))]
h=hec(); print(len(h),flush=True); T=cKDTree(xyz(h.RAJ2000.values,h.DEJ2000.values))
U='https://irsa.ipac.caltech.edu/data/WISE/VarWISE/catalogs/VarWISE.tbl'
pos=0;buf=b'';hdr=[];cols=None;out=[];n=0;fail=0
def proc(lines):
    global cols,n
    rows=[]
    for l in lines:
        if l[:1]==b'\\': continue
        if l[:1]==b'|':
            hdr.append(l.decode()); continue
        if cols is None:
            b=[i for i,c in enumerate(hdr[0]) if c=='|']; names=[hdr[0][b[i]+1:b[i+1]].strip() for i in range(len(b)-1)]
            cols=(names,b)
        rows.append(l.decode('latin1'))
    if not rows: return
    n+=len(rows); nm,b=cols; ir,id_=nm.index('ra'),nm.index('dec')
    ra=np.array([float(r[b[ir]:b[ir+1]]) for r in rows]);de=np.array([float(r[b[id_]:b[id_+1]]) for r in rows])
    d,i=T.query(xyz(ra,de)); s=d*206265
    for k in np.where(s<30)[0]:
        out.append([rows[k][b[j]:b[j+1]].strip() for j in range(len(nm))]+[int(h.PGC[i[k]]),s[k]])
size=None
while True:
    try:
        r=requests.get(U,headers={'Range':f'bytes={pos}-','User-Agent':'python-research-client'},stream=True,timeout=40)
        if r.status_code==416: break
        if pos and r.status_code!=206: raise Exception(f'status {r.status_code}')
        if size is None: size=int(r.headers['Content-Length'])
        for c in r.iter_content(1<<22):
            pos+=len(c); buf+=c; L=buf.split(b'\n'); buf=L.pop(); proc(L)
        if pos>=size: break
    except Exception as e:
        fail+=1; print('retry',pos,str(e)[:80],flush=True); time.sleep(1)
        if fail>60: break
if buf: proc([buf])
d=pd.DataFrame(out,columns=cols[0]+['PGC','sep']); d.to_csv('varwise_hecate.csv',index=False); print('DONE',n,len(d),pos,size)
