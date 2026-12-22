"""Every VizieR catalogue with an entry within 5" of a position (CfA mirror)."""
import sys,requests,pandas as pd,re
from concurrent.futures import ThreadPoolExecutor as T
v=pd.read_pickle('vet.jsonl.pkl').set_index('tic')
def f(t):
    d=v.loc[t]
    for k in range(3):
        try:
            x=requests.get('https://vizier.cfa.harvard.edu/viz-bin/asu-tsv',params={'-c':f'{d.ra:.6f} {d.dec:+.6f}','-c.rs':'3','-out.max':'3','-out.meta':''},timeout=60).text;break
        except Exception as e:x=''
    n=re.findall(r'#Name: (\S+)',x);ti=re.findall(r'#Title: (.*)',x);return t,len(x),sorted(set(n)),ti
if __name__=='__main__':
    L=list(map(int,sys.argv[1:]))
    with T(4) as ex:
        for t,k,n,ti in ex.map(f,L):
            print(t,k,len(n),' '.join(a for a in n if re.search(r'^J/|vsx|tess|/toi',a,re.I)),flush=True)
