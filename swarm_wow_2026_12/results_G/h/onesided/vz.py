import requests,sys
from concurrent.futures import ThreadPoolExecutor
S={'277565268':(311.12404,54.10194),'459789367':(144.52800,56.01869),'428942240':(58.20409,53.48367),'8669966':(248.37135,30.49907),'169532543':(78.04381,-13.19960),'200440270':(70.89667,-42.67583)}
def one(a):
    t,(ra,dec),src=a
    p={"-c":f"{ra:.6f} {dec:+.6f}","-c.rs":"4"}
    if src: p.update({"-source":src,"-out.max":3,"-out.all":""})
    else: p.update({"-out.max":1,"-out.meta":""})
    try:
        r=requests.get("https://vizier.cfa.harvard.edu/viz-bin/asu-tsv",params=p,timeout=45);return a,r.text
    except Exception as e: return a,'FAIL '+repr(e)[:80]
if __name__=='__main__':
    J=[(t,c,s) for t,c in S.items() for s in ('B/vsx/vsx','B/mk/mktypes')]
    with ThreadPoolExecutor(5) as p:
        for (t,c,s),x in p.map(one,J):
            L=[l for l in x.splitlines() if l and not l.startswith('#')];print(t,s,' / '.join(q.strip()[:200] for q in L[3:6]) if len(L)>3 else (x[:80] if 'FAIL' in x else 'none'))
