# fetch+search+delete: python stream.py LIST OUT PART(0/1)
import sys,os,pickle,search,fetch,time
from concurrent.futures import ThreadPoolExecutor
os.makedirs('lc',exist_ok=True)
names,out,part=sys.argv[1],sys.argv[2],int(sys.argv[3]); fs=open(names).read().split()[part::2]
E=[];B=[];K={};n={}
def go(f):
    r=fetch.one(f); return f,r
with ThreadPoolExecutor(5) as ex:
    for i in range(0,len(fs),50):
        for f,r in ex.map(go,fs[i:i+50]):
            n[r]=n.get(r,0)+1; p='lc/'+f.replace('_lc.fits','.npz')
            if not os.path.exists(p): continue
            e,b,a=search.one(p); E+=e;B.append(b)
            if a: K.setdefault((b['sector'],b['cam'],b['ccd']),[]).append((b['tic'],a))
            os.remove(p)
        if i%500==0:
            print(i,len(fs),n,time.strftime('%T'),flush=True)
        if i%2000==0: pickle.dump((E,B,K),open(f'{out}_{part}.pkl','wb'))
pickle.dump((E,B,K),open(f'{out}_{part}.pkl','wb')); print('done',n,len(B),flush=True)
