import sys; sys.path.insert(0,'/home/user/astro-hunter/swarm_wow_2026_12')
from tools import *
import concurrent.futures as cf
ra,de=281.2871,-3.0797; O=WORK+'/recheck/chandra/'
def orb():
    b='https://cxc.cfa.harvard.edu/cdaftp/byobsid/2/11232/primary/'; h=get(b).decode(); f=re.findall(r'href="(orbitf[^"]*eph1\.fits\.gz)"',h); open(O+'orbit.fits.gz','wb').write(get(b+f[0],timeout=120)); return f
def vz(s,r): return vizier_rows(s,ra,de,r)
def atnf():
    t=get('https://www.atnf.csiro.au/research/pulsar/psrcat/proc_form.php',{'version':'2.7.0','Name':'Name','P0':'P0','RaJ':'RaJ','DecJ':'DecJ','startUserDefined':'true','sort_attr':'jname','sort_order':'asc','condition':'raj>18:43 && raj<18:47 && decj>-4:00 && decj<-2:00','ephemeris':'short','coords_unit':'raj/decj','style':'Long with last digit error','no_value':'*','x_axis':'','y_axis':'','state':'query','table_bottom.x':'40','table_bottom.y':'10'},timeout=60).decode('utf8','replace'); m=re.search(r'<pre>(.*?)</pre>',t,re.S); return m.group(1)[:3500] if m else 'EMPTY PAGE'
def cats():
    t=get('https://ar5iv.labs.arxiv.org/html/1608.00077').decode('utf8','replace'); t=re.sub(r'<[^>]+>|\s+',' ',t); return '\n'.join('...'+t[max(0,m.start()-200):m.end()+300] for m in list(re.finditer(r'(at least|minimum|more than|larger than)[^.]{0,40}(counts|photons)',t))[:4])
J={'orbit':(orb,),'ukidss':(vz,'II/316',5),'2mass':(vz,'II/246',5),'glimpse':(vz,'II/293',5),'psc_csc21':(vz,'IX/70',8),'4xmm':(vz,'IX/69',15),'racs':(vz,'J/other/PASA/38.58',30),'atnf':(atnf,),'cats':(cats,)}
with cf.ThreadPoolExecutor(3) as x:
    f={x.submit(*v):k for k,v in J.items()}
    for q in cf.as_completed(f):
        try: print('##',f[q],'\n',str(q.result())[:3500],flush=True)
        except Exception as e: print('##',f[q],'FAILED',repr(e)[:200],flush=True)
