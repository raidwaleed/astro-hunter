"""Does a downloaded project name TIC 410308061?  python -I github_lists.py OUTDIR REPO_DIR [REPO_DIR ...]
Reads every file as data (never runs any): catalogue numbers, names, sky position, period (x0.5, 1, 2, 3).
Writes OUTDIR/<owner>__<repo>_tics.txt with every TIC number the project names."""
import csv,gzip,math,os,re,subprocess,sys
csv.field_size_limit(10**9)
P=.8921262;RA,DE=299.0285,-54.7157
IDS={'410308061','1923244057','1923244115','410308059','6641275429787373696','6641276181407242112','19560663-54425','19560628-54425'}
OPEN={'466172336','328805231','6094102471799587584','14050908-48215','UCAC4 209-080011'}
SKIP=('.png','.jpg','.jpeg','.gif','.mp4','.webm','.woff','.woff2','.ico')
rx=re.compile(r'(?i)tic[\s_\-:="\']*(?:id)?[\s_\-:="\']*0*(\d{4,11})')
def num(x):
    try:return float(x)
    except Exception:return None
def near(v,tol=2e-4):return next((k for k in(.5,1,2,3) if v and abs(v/(P*k)-1)<tol),None)
out=sys.argv[1];os.makedirs(out,exist_ok=True)
for r in sys.argv[2:]:
    r=r.rstrip('/');S=set();ids=set();per=set();pos=set();n=0;lfs=[];opaque=[]
    for d,ds,fs in os.walk(r):
        ds[:]=[x for x in ds if x!='.git']
        for f in fs:
            p=os.path.join(d,f);q=os.path.relpath(p,r);n+=1;S|={int(x) for x in rx.findall(q)}
            if os.path.islink(p) or f.lower().endswith(SKIP):continue
            b=open(p,'rb').read()
            if b[:40].startswith(b'version https://git-lfs'):lfs.append(q);continue
            if f.lower().endswith('.pdf'):b=subprocess.run(['pdftotext',p,'-'],capture_output=True).stdout
            elif f.lower().endswith('.gz'):
                try:b=gzip.decompress(b)
                except Exception:opaque.append(q);continue
            elif b'\0' in b[:4096]:opaque.append(q)
            t=b.decode('utf8','ignore')
            ids|={(i,q) for i in IDS|OPEN if re.search(r'(?<!\d)0*'+i+(r'(?!\d)' if '-' not in i else ''),t+' '+q)}
            S|={int(x) for x in rx.findall(t)}
            for v in re.findall(r'(?i)period[a-z_]*["\']?\s*[:=]\s*([0-9.]+(?:[eE][-+]?\d+)?)',t):
                if near(num(v)):per.add((q,v))
            if f.lower().endswith(('.csv','.csv.gz','.tsv','.tsv.gz')):
                rows=list(csv.reader([x for x in t.splitlines() if x.strip() and not x.startswith('#')],delimiter='\t' if '.tsv' in f.lower() else ','))
                if not rows:continue
                h=[c.strip().lower() for c in rows[0]]
                ti=[i for i,c in enumerate(h) if c in('tic','tic_id','ticid','target','id','star','name')];pi=[i for i,c in enumerate(h) if re.match(r'(p|per|p_d)(_|$)|.*period',c)]
                ri=[i for i,c in enumerate(h) if c in('ra','ra_deg','raj2000','ra_j2000')];di=[i for i,c in enumerate(h) if c in('dec','dec_deg','dej2000','de','dec_j2000')]
                for w in rows[1:]:
                    g=lambda i:num(w[i]) if i<len(w) else None
                    name=None
                    for i in ti:
                        v=g(i)
                        if v is not None and 1e3<v<1e11:name=int(v);S.add(name)
                    for i in pi:
                        if near(g(i)):per.add((q,name,g(i)))
                    for i,j in zip(ri,di):
                        a,e=g(i),g(j)
                        if a is not None and e is not None and 60*math.hypot((a-RA)*math.cos(math.radians(DE)),e-DE)<1.5:pos.add((q,name,a,e))
    print(f'## {r}: files {n}, stars named {len(S)}\n   catalogue hits: {sorted(ids)}\n   position hits (<1.5 arcmin): {sorted(pos,key=str)[:10]}\n   period hits: {sorted(per,key=str)[:15]}\n   LFS stubs, contents not here: {len(lfs)} {lfs[:5]}\n   binary files, only raw bytes searched: {len(opaque)} {opaque[:8]}')
    open(os.path.join(out,'__'.join(r.split('/')[-2:])+'_tics.txt'),'w').write('\n'.join(map(str,sorted(S))))
