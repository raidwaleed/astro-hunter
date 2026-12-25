# robust resumable stream of a big .fits.gz; keeps only chosen columns, chunk npz per HDU
import sys,time,zlib,numpy as np,requests,re,os
url,out=sys.argv[1],sys.argv[2]; keep=set(open(sys.argv[3]).read().split()) if len(sys.argv)>3 else None
hdronly=len(sys.argv)>4
S=requests.Session(); t0=time.time()
def raw():
    pos=0; tot=None; fails=0
    while tot is None or pos<tot:
        try:
            r=S.get(url,headers={'Range':f'bytes={pos}-'},stream=True,timeout=20)
            if r.status_code!=206: raise IOError(r.status_code)
            tot=int(r.headers['Content-Range'].split('/')[1])
            for c in r.iter_content(1<<20):
                pos+=len(c); fails=0; yield c
        except Exception as e:
            fails+=1; print('retry',pos,repr(e)[:90],flush=True); time.sleep(min(1+fails,8))
            if fails>40: raise
buf=bytearray(); d=zlib.decompressobj(31); src=raw(); nin=0
def need(n):
    global nin
    while len(buf)<n:
        c=next(src); nin+=len(c); buf.extend(d.decompress(c))
def take(n):
    need(n); b=bytes(buf[:n]); del buf[:n]; return b
def header():
    cards=[]
    while True:
        b=take(2880).decode('latin1')
        for i in range(0,2880,80):
            c=b[i:i+80]
            if c.startswith('END '): return cards
            cards.append(c)
def kv(cards):
    h={}
    for c in cards:
        if c[8:10]=='= ':
            v=c[10:].strip()
            v=v[1:].split("'")[0].strip() if v.startswith("'") else v.split('/')[0].strip()
            h[c[:8].strip()]=v
    return h
T={'L':'S1','B':'u1','I':'>i2','J':'>i4','K':'>i8','E':'>f4','D':'>f8','A':'S','X':'u1'}
hd=0
while True:
    try: cards=header()
    except StopIteration: break
    h=kv(cards); open(f'{out}_h{hd}.txt','w').write('\n'.join(cards))
    n=int(h['NAXIS'])
    if n==0: hd+=1; continue
    w,N=int(h['NAXIS1']),int(h['NAXIS2']); pc=int(h.get('PCOUNT','0'))
    names,forms=[],[]
    for i in range(1,int(h['TFIELDS'])+1):
        m=re.match(r'(\d*)([LBIJKEDAXPQ])',h[f'TFORM{i}']); k=int(m[1] or 1); t=m[2]
        names.append(h[f'TTYPE{i}'])
        forms.append(f'S{k}' if t=='A' else (f'({k},)' if k!=1 else '')+T.get(t,'>i4'))
    dt=np.dtype({'names':names,'formats':forms}); print('HDU',hd,h.get('EXTNAME'),N,w,dt.itemsize,len(names),round(time.time()-t0),flush=True)
    assert dt.itemsize==w
    if hdronly and hd==int(sys.argv[4]): break
    use=[c for c in names if keep is None or c.lower() in keep]; parts=[]; left=N
    while left:
        m=min(left,20000); a=np.frombuffer(take(m*w),dt)
        parts.append({c:a[c].astype(a[c].dtype.newbyteorder('=')) for c in use}); left-=m
        if (N-left)%400000<20000: print(N-left,nin>>20,'MB',round(time.time()-t0),flush=True)
    if N: np.savez_compressed(f'{out}_h{hd}.npz',**{c:np.concatenate([p[c] for p in parts]) for c in use})
    pad=(-(N*w+pc))%2880; 
    if pc: take(pc)
    take(pad); hd+=1
print('done',round(time.time()-t0))
