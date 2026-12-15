from pathlib import Path
import concurrent.futures, subprocess, csv, re, hashlib,sys
def ident(u):return re.search(r'level2_(.*?)D[1-6]_spx',u)[1]
def choose():
 urls=sorted(set(re.findall(r'<TD>(https://irsa.ipac.caltech.edu/ibe/data/spherex/dr1/level2/[^<]*?fits)</TD>',Path('inputs/spimgs.xml').read_text())))
 used={ident(r['url']) for r in csv.DictReader(open('original_frames.csv'))}
 used.update(ident(u) for u in Path('pilots.txt').read_text().splitlines())
 assert len(used)==73 and len(urls)==484
 tasks=[]
 for d,n in [(3,32),(4,32),(5,16),(6,16)]:
  eligible=[u for u in urls if ('/'+str(d)+'/') in u and ident(u) not in used]
  selected=sorted(eligible,key=lambda u:hashlib.sha256(u.encode()).hexdigest())[:n]
  assert len(selected)==n
  for j,u in enumerate(selected):
   assert ident(u) not in used
   used.add(ident(u))
   tasks.append(('native/h%d_%02d.fits'%(d,j),u+'?center=47.37202426,-69.07423262&size=0.07'))
 return tasks
def download(t):
 fn,url=t;p=Path(fn)
 if p.exists() and p.stat().st_size>3800000 and p.stat().st_size%2880==0:return
 res=subprocess.run(['curl','-fsSL','--max-time','70','--retry','1','--max-filesize','6500000','-o',fn,url],capture_output=True)
 print(fn,res.returncode,p.stat().st_size if p.exists() else 0,flush=True)
if __name__=='__main__':
 tasks=choose()
 with open('frames.csv','w') as f:
  w=csv.writer(f);w.writerow(['filename','url']);w.writerows(tasks)
 if '--fetch' in sys.argv:
  Path('native').mkdir(exist_ok=True)
  with concurrent.futures.ThreadPoolExecutor(4) as ex:list(ex.map(download,sorted(tasks,key=lambda t:t[0].split('_')[1])))

