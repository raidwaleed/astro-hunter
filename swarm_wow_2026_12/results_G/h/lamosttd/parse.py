import zlib,sys,glob,os,time,pickle,struct
import numpy as np
kind=sys.argv[1]; pre=f"dl/{kind}."; total=int(sys.argv[2])
RL={'mrs':15254,'lrs':4452}[kind]
F={'mrs':[32,4,4,8,4,800,500,500,500,2,2000]+[1800]*6+[100],'lrs':[32,4,4,8,4,800,800,700,500,500,500,500,100]}[kind]
N={'mrs':'uid ra dec gp nobs obsid teff logg feh nexp t b0 b1 r0 r1 br0 br1 var'.split(),'lrs':'uid ra dec gp nobs obsid t z teff logg feh rv var'.split()}[kind]
off=np.r_[0,np.cumsum(F)];assert off[-1]==RL
c={n:(off[i],off[i+1]) for i,n in enumerate(N)}
d=zlib.decompressobj(31);buf=b"";started=False;out=[];tot=0
S=('obsid','teff','logg','feh','t','b1','r1','br1','br0','var') if kind=='mrs' else ('obsid','teff','logg','feh','t','rv','z','var')
s=lambda r,n:r[c[n][0]:c[n][1]].rstrip(b"\0 ").decode('latin1')
n=(total+3999999)//4000000
for k in range(n):
    while not os.path.exists(f"{pre}{k:04d}"): time.sleep(1)
    buf+=d.decompress(open(f"{pre}{k:04d}","rb").read())
    if not started:
        i=buf.find(b"XTENSION");e=buf.find(b"END"+b" "*77,i);buf=buf[(e//2880+1)*2880:];started=True
    m=len(buf)//RL
    for j in range(m):
        r=buf[j*RL:(j+1)*RL];tot+=1
        nobs=struct.unpack('>i',r[c['nobs'][0]:c['nobs'][1]])[0]
        if nobs<3 and not(kind=='mrs' and nobs==2 and False): continue
        ra,de=struct.unpack('>ff',r[c['ra'][0]:c['dec'][1]]);gp=struct.unpack('>q',r[c['gp'][0]:c['gp'][1]])[0]
        out.append((s(r,'uid'),ra,de,gp,nobs)+tuple(s(r,x) for x in S))
    buf=buf[m*RL:]
    print(k,tot,len(out),flush=True)
pickle.dump((('uid','ra','dec','gp','nobs')+S,out),open(f"{kind}_3plus.pkl","wb"))
print("END",tot,len(out))
