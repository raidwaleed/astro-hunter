import requests,os,zipfile,io,re,tarfile,gzip
from concurrent.futures import ThreadPoolExecutor
IDS=[25595988,25594624,25227812,24547891,25139782,25091874,17315090,13857843,25583146,25082086,24985622,24842129,24737005,23351697,15492075,20528564,25619780,25621960,25361496,25597546]
pat=re.compile(rb'158406087|7732-2225|5390050335756327040|139103312|HIP ?96866|HD ?186120|2049132405932583680|131133986|HIP ?61893|6160666115465003904|219422823|4772544432132063616|233190203|1693818007850160896')
def scan(name,b,out,dep=0):
    if dep>2: return
    try:
        if name.endswith('.zip'):
            z=zipfile.ZipFile(io.BytesIO(b))
            for n in z.namelist(): scan(n,z.read(n),out,dep+1) if not n.endswith('/') else None
            return
        if name.endswith(('.tar.gz','.tgz','.tar')):
            z=tarfile.open(fileobj=io.BytesIO(b))
            for m in z:
                if m.isfile(): scan(m.name,z.extractfile(m).read(),out,dep+1)
            return
        if name.endswith('.gz'): b=gzip.decompress(b)
        if name.endswith('.pdf'):
            import subprocess; p=f'zen/{abs(hash(name))}.pdf'; open(p,'wb').write(b); b=subprocess.run(['pdftotext',p,'-'],capture_output=True).stdout
            if not b: out.append((name,'pdf text empty'))
    except Exception as e: out.append((name,repr(e)[:80]));return
    for m in list(pat.finditer(b))[:6]:
        out.append((name,b[max(0,m.start()-100):m.end()+260].decode('utf8','replace').replace('\n',' | ')))
def one(i):
    out=[]
    try:
        j=requests.get(f'https://zenodo.org/api/records/{i}',timeout=60).json()
        fs=[(f['key'],f['size']) for f in j['files']]
        scan('description',j['metadata'].get('description','').encode(),out)
        for f in j['files']:
            if f['size']>120e6: out.append((f['key'],'SKIPPED size',f['size']));continue
            b=requests.get(f['links']['self'],timeout=100).content; scan(f['key'],b,out)
        return i,j['metadata']['title'][:80],[c.get('name')and'' for c in []],fs[:8],len(fs),out
    except Exception as e: return i,'FAIL',repr(e)[:200],out
with ThreadPoolExecutor(5) as ex:
    for r in ex.map(one,IDS): print(*r[:2],r[3:5]if len(r)>4 else r[2]);[print('     >>',o) for o in r[-1]]
