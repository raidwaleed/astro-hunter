import subprocess,sys,numpy as np,io
from astropy.io import fits
from concurrent.futures import ThreadPoolExecutor
U='https://caltech.box.com/index.php?rm=box_download_shared_file&shared_name=m90be6hpsjypknrwswkfvw2npiqfotc3&file_id=f_2663043674393'
b=open('oo/head.bin','rb').read()
h0=fits.Header.fromstring(b[:2880*20].split(b'END'+b' '*77)[0].decode('latin1'))
i=b.find(b'XTENSION'); j=b.find(b'END'+b' '*77,i); 
h=fits.Header.fromstring(b[i:j].decode('latin1')); off=((j+80+2879)//2880)*2880
L,N=h['NAXIS1'],h['NAXIS2']; print(L,N,off,off+L*N)
cd=fits.ColDefs([fits.Column(name=h[f'TTYPE{k}'],format=h[f'TFORM{k}']) for k in range(1,h['TFIELDS']+1)])
dt=cd.dtype.newbyteorder('>'); assert dt.itemsize==L
def rows(a,n):
    s=off+a*L
    for _ in range(4):
        r=subprocess.run(['curl','-sSL','-m','60','-b','cj','-r',f'{s}-{s+n*L-1}',U],capture_output=True)
        if len(r.stdout)==n*L: return np.frombuffer(r.stdout,dt)
    raise SystemExit('range failed %d %s'%(len(r.stdout),r.stderr[:200]))
def find(sid):
    lo,hi=0,N; slo,shi=0,None
    first=rows(0,1)['source_id'][0]; last=rows(N-1,1)['source_id'][0]; slo,shi=int(first),int(last); q=0
    while hi-lo>300:
        # 8-way probing
        ps=sorted(set(int(lo+(hi-lo)*f) for f in np.arange(1,8)/8))
        with ThreadPoolExecutor(4) as ex: v=[int(x['source_id'][0]) for x in ex.map(lambda p:rows(p,1),ps)]
        for p,x in zip(ps,v):
            if x<=sid: lo=p
            else: hi=p;break
        q+=1
    d=rows(lo,min(hi-lo+2,N-lo)); assert np.all(np.diff(d['source_id'].astype('i8'))>0)
    ok=d['source_id'][0]<=sid<=d['source_id'][-1]
    m=d[d['source_id']==sid]; print('SID',sid,'bracket ok',ok,int(d['source_id'][0]),int(d['source_id'][-1]),'rows',len(m),flush=True)
    return m
for s in sys.argv[1:]:
    m=find(int(s))
    if len(m):
        r=m[0]
        for n in dt.names: print('  ',n,r[n])
