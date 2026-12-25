import sys;sys.path.insert(0,'/home/user/astro-hunter/swarm_wow_2026_12')
from tools import *
from concurrent.futures import ThreadPoolExecutor
c=pd.read_csv(WORK+'/lists/exofop_ctoi_cache.csv',low_memory=False);r=c[c['TIC ID']==219422823].iloc[0];print(r.dropna().to_string(),flush=True)
def z():
    j=requests.get('https://zenodo.org/api/records/19661443',timeout=40,headers=UA).json();o=''
    for f in j['files']:
        o+=f"{f['key']} {f['size']}\n"
        if f['size']<3e7 and f['key'].lower().endswith(('csv','txt','dat')):
            t=requests.get(f['links']['self'],timeout=60,headers=UA).text.splitlines()
            m=[l for l in t if '219422823' in l]
            if m:o+=t[0][:1500]+'\n'+'\n'.join(x[:1500] for x in m)+'\n'
    return o
def zq():
    return [(h['id'],h['metadata']['title'][:90]) for h in requests.get('https://zenodo.org/api/records',params=dict(q='"219422823"',size=10),timeout=40,headers=UA).json()['hits']['hits']]
def lists():return dr4_lists(4772544432132063616)
def bright():return gaia("select source_id,classprob_dsc_combmod_star from gaiadr3.gaia_source where source_id=4772544432132063616",budget_s=40).to_string()
def eb():
    t=vizier_rows('J/MNRAS/506/2269',80.0442,-50.6148,20);L=[l for l in t.splitlines() if l and l[0]!='#'];return L[:6]
def viz():
    v=vizier_cone(80.0442,-50.6148,3);return len(v),{k:x[:70] for k,x in v.items() if re.search('binar|halo|metal|planet|TESS|RAVE|GALAH|speckle|spectro|LAMOST|subdwarf|proper',x,re.I)}
def arx():
    o=[]
    for q in ('all:"219422823"','all:"4772544432132063616"','abs:TESS AND abs:"halo" AND abs:"planet candidate"','abs:transiting AND abs:"thick disk" AND abs:"metal-poor" AND abs:TESS'):
        t=get('https://export.arxiv.org/api/query',dict(search_query=q,max_results=15,sortBy='submittedDate',sortOrder='descending')).decode();o.append((q,[' '.join(x.split())[-100:] for x in re.findall(r'<entry>.*?<title>(.*?)</title>',t,re.S)]))
    return o
with ThreadPoolExecutor(7) as e:
    F={f.__name__:e.submit(f) for f in (z,zq,lists,eb,viz,arx)}
    for k,f in F.items():
        try: print('##',k,f.result(timeout=100),flush=True)
        except Exception as x: print('##',k,'FAILED',repr(x)[-250:],flush=True)
