import sys; sys.path.insert(0,'/home/user/astro-hunter/swarm_wow_2026_12'); from tools import *
b=pd.read_csv('fbox.csv'); b=b[b.ev=='up']
for x in b.itertuples():
    try:
        t=get('https://vizier.cfa.harvard.edu/viz-bin/asu-tsv',{'-source':'B/vsx/vsx','-c':f'{x.ra:.6f} {x.dec:+.6f}','-c.rs':'5','-out.max':'5'},host='vizier',timeout=20,tries=1).decode('utf8','replace')
        q=[l for l in t.splitlines() if l and l[0]!='#']; print(x.source_id,'VSX',q[-1] if len(q)>3 else 'no row',flush=True)
    except Exception as e: print(x.source_id,'VSX FAIL',flush=True)
